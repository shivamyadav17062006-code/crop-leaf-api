import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
import csv
from datetime import datetime
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

load_dotenv()

from classifier import LeafClassifier
from advisor import diagnose, load_knowledge_map
from feature_extractor import extract_features, rule_based_cv_diagnosis
from weather_engine import get_weather, calculate_weather_risk, calculate_severity_score
from integrations import get_chatgpt_advice, log_to_webhook

app = Flask(__name__)
CORS(app)

# CONFIG
# On Vercel, only /tmp is writable. Same applies to Render for temporary storage.
UPLOAD_FOLDER = '/tmp/uploads'
HISTORY_FILE = '/tmp/history.csv'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# ENSURE DIRECTORIES EXIST
try:
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
except Exception as e:
    print(f"Directory creation error: {e}")

# LABEL MAPPING: ML Output -> Knowledge Map Keys
LABEL_MAP = {
    "Cereals & Food Grains (leaf)": "cereal_foodgrains",
    "commercial and cash group": "commercial_cash",
    "horticulture crops": "horticulture",
    "plantation crops": "plantation",
    "medicinal/ flower crops": "medicinal"
}

def map_crop_class(ml_label):
    if not ml_label: return "horticulture"
    # Clean up common variations
    clean_label = ml_label.strip().lower()
    for key, val in LABEL_MAP.items():
        if key.lower() in clean_label or clean_label in key.lower():
            return val
    return "horticulture" # fallback

try:
    if not os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Timestamp', 'Filename', 'Predicted_Class', 'Confidence', 'Detected_Disease', 'Severity'])
except Exception as e:
    print(f"History file init error: {e}")

# Initialize Classifier
classifier = LeafClassifier()

@app.route('/status')
def status():
    return jsonify({
        'simulation_mode': classifier.simulation_mode,
        'model_found': not classifier.simulation_mode,
        'model_path': classifier.model_path,
        'labels_path': classifier.labels_path
    })

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400
    
    file = request.files['image']
    symptoms = request.form.get('symptoms', '')
    
    # Weather and Severity inputs
    lat = request.form.get('lat', type=float)
    lon = request.form.get('lon', type=float)
    manual_temp = request.form.get('temp', type=float)
    manual_hum = request.form.get('humidity', type=float)
    manual_rain = request.form.get('rainfall', type=float)
    leaf_infection = request.form.get('leaf_infection', type=float, default=20.0)
    spread_rate = request.form.get('spread_rate', type=float, default=5.0)
    
    try:
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        # 5. File Type Check
        if not file.filename.lower().endswith(('.png', '.jpg', '.jpeg')):
            return jsonify({'error': 'Invalid file type. Supports: PNG, JPG, JPEG'}), 400

        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        # 6. Debug Print
        print(f"📂 Processing Image: {filepath}")
        
        file.save(filepath)

        # 1. ML Prediction (Crop Class)
        raw_crop_class, confidence, all_scores = classifier.predict(filepath)
        crop_class = map_crop_class(raw_crop_class)

        # --- SMART LOGIC ---
        status_msg = "success"
        if confidence < 0.6 and not classifier.simulation_mode:
            status_msg = "low_confidence"
        
        # 2. Rule Engine Diagnosis (Specific Disease)
        advisor_result = diagnose(symptoms, crop_class if confidence > 0.5 else None)

        disease = advisor_result['disease']
        severity = advisor_result['severity']
        
        # 3. CV Feature Extraction (always run for context)
        cv_features = extract_features(filepath)
        
        # 4. Smart Fallback if unknown
        if disease in ["Undetermined", "Unknown"]:
            cv_rule_result = rule_based_cv_diagnosis(cv_features)
            
            if cv_rule_result != "Unknown":
                disease = cv_rule_result
                severity = "medium"
            else:
                disease = "Possible Nutrient Deficiency"
                severity = "low"
                
            advisor_result['medicine'] = "Adjust nutrient balance following soil test recommendations."
            advisor_result['prevention'] = "Maintain balanced NPK applications and monitor."

        # --- Weather & Severity Scoring Phase 3 ---
        if manual_temp is not None and manual_hum is not None and manual_rain is not None:
            weather_data = {"temp": manual_temp, "humidity": manual_hum, "rainfall": manual_rain}
        elif lat is not None and lon is not None:
            weather_data = get_weather(lat, lon)
        else:
            weather_data = {"temp": 28, "humidity": 65, "rainfall": 10} # fallback defaults
            
        weather_risk_level, weather_risk_score = calculate_weather_risk(
            weather_data['temp'], weather_data['humidity'], weather_data['rainfall']
        )
        
        sev_score, sev_cat, sev_color = calculate_severity_score(
            leaf_infection, spread_rate, weather_risk_score
        )
        
        # Override severity color based on calculated score
        severity = sev_color

        # --- Week 3: ChatGPT Advice Layer (now crop-specific) ---
        ai_advice = get_chatgpt_advice(
            disease, sev_cat, weather_data,
            crop_class=crop_class, symptoms=symptoms, cv_features=cv_features
        )

        # 4. Final Result Assembly
        result = {
            'status': status_msg,
            'crop_class': crop_class,
            'confidence': confidence,
            'all_scores': all_scores,
            'disease': disease,
            'severity': severity,
            'medicine': advisor_result['medicine'],
            'prevention': advisor_result['prevention'],
            'fertilizer': advisor_result['fertilizer'],
            'hindi_advice': advisor_result['hindi_advice'],
            'chatgpt_advice': ai_advice,
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'weather_risk': weather_risk_level,
            'weather_data': weather_data,
            'severity_score': sev_score,
            'severity_category': sev_cat
        }

        # --- Week 4: Google Sheets / DB Integrations ---
        # Log to local CSV
        try:
            with open(HISTORY_FILE, 'a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([
                    result['timestamp'], 
                    filename, 
                    crop_class, 
                    f"{confidence:.2f}", 
                    result['disease'], 
                    result['severity']
                ])
        except Exception as e:
            print(f"Log error: {e}")

        # Log to Google Sheets via Webhook
        log_to_webhook(result)

        return jsonify(result)

    except Exception as e:
        import traceback
        print(f"❌ CRITICAL ERROR: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'error': 'Server Analysis Failed', 'details': str(e)}), 500


@app.route('/predict_sample', methods=['POST'])
def predict_sample():
    sample_path = 'sample_leaf.jpg'
    if not os.path.exists(sample_path):
        return jsonify({'error': 'Sample image not found on server'}), 404
    
    # Simulator symptoms
    symptoms = "brown spots, yellow halo, concentric rings"
    
    crop_class, confidence, all_scores = classifier.predict(sample_path)
    advisor_result = diagnose(symptoms, crop_class if confidence > 0.6 else None)
    
    weather_risk_level, weather_risk_score = calculate_weather_risk(30, 85, 60) # High risk values for sample
    sev_score, sev_cat, sev_color = calculate_severity_score(45.0, 3.0, weather_risk_score)

    ai_advice = get_chatgpt_advice(
        advisor_result['disease'], sev_cat, {"temp": 30, "humidity": 85, "rainfall": 60},
        crop_class=crop_class, symptoms=symptoms
    )

    result = {
        'status': 'success',
        'crop_class': crop_class,
        'confidence': confidence,
        'all_scores': all_scores,
        'disease': advisor_result['disease'],
        'severity': sev_color,
        'medicine': advisor_result['medicine'],
        'prevention': advisor_result['prevention'],
        'fertilizer': advisor_result['fertilizer'],
        'hindi_advice': advisor_result['hindi_advice'],
        'chatgpt_advice': ai_advice,
        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        'weather_risk': weather_risk_level,
        'weather_data': {"temp": 30, "humidity": 85, "rainfall": 60},
        'severity_score': sev_score,
        'severity_category': sev_cat
    }
    
    log_to_webhook(result)
    
    return jsonify(result)

@app.route('/history', methods=['GET'])
def get_history():
    history = []
    try:
        if os.path.exists(HISTORY_FILE):
            with open(HISTORY_FILE, 'r') as f:
                reader = csv.DictReader(f)
                all_rows = list(reader)
                history = all_rows[-15:]
                history.reverse()
    except Exception as e:
        print(f"Read error: {e}")
    
    return jsonify(history)

if __name__ == '__main__':
    # Use PORT environment variable for Render, fallback to 5001 for local dev
    port = int(os.environ.get('PORT', 5001))
    app.run(host='0.0.0.0', port=port, debug=True)
