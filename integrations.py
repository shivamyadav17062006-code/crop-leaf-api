import os
import json
import requests
from datetime import datetime
from pathlib import Path

# ==========================================
# WEEK 3: ChatGPT AI Advisory Integration
# (Upgraded: crop-specific smart advice)
# ==========================================

KM_PATH = Path(__file__).parent / "knowledge_map.json"

def _load_km():
    if KM_PATH.exists():
        with open(KM_PATH) as f:
            return json.load(f)
    return {}

def _build_smart_mock(disease, severity_category, weather_data, crop_class=None, symptoms=None, cv_features=None):
    """
    Generate detailed, crop-specific mock advice using the knowledge_map
    instead of returning a generic 'fungal disease' message.
    """
    km = _load_km()

    # --- Pull knowledge map data for this disease ---
    disease_info = {}
    crop_display = crop_class or "Unknown Crop"
    crop_hindi = ""
    matched_crops = []

    for class_key, class_data in km.items():
        diseases = class_data.get("diseases", {})
        if disease in diseases:
            disease_info = diseases[disease]
            crop_display = class_data.get("display", class_key)
            crop_hindi = class_data.get("hindi", "")
            matched_crops = class_data.get("crops", [])
            break
        # Also try partial match
        for d_name, d_data in diseases.items():
            if disease.lower() in d_name.lower() or d_name.lower() in disease.lower():
                disease_info = d_data
                crop_display = class_data.get("display", class_key)
                crop_hindi = class_data.get("hindi", "")
                matched_crops = class_data.get("crops", [])
                break
        if disease_info:
            break

    # --- Build weather context ---
    temp = weather_data.get('temp', 28)
    hum = weather_data.get('humidity', 65)
    rain = weather_data.get('rainfall', 10)

    if hum > 75:
        weather_cause = "High humidity is accelerating fungal growth"
    elif temp > 35:
        weather_cause = "Extreme heat is stressing the plant"
    elif rain > 50:
        weather_cause = "Heavy rainfall creates ideal conditions for disease spread"
    else:
        weather_cause = "Current conditions are moderate"

    # --- Build CV feature context ---
    cv_note = ""
    if cv_features:
        color = cv_features.get("color", "unknown")
        spots = cv_features.get("spots", "none")
        if color == "yellow" and spots == "brown":
            cv_note = "Visual analysis confirms yellowing leaves with brown lesions. "
        elif color == "yellow":
            cv_note = "Visual analysis shows yellowing — possible nutrient deficiency. "
        elif spots == "brown":
            cv_note = "Visual analysis detects brown spot patterns on leaf surface. "

    # --- Healthy crop ---
    if disease == "Healthy":
        return (
            f"🌿 Great news! Your {crop_display} crop appears healthy.\n"
            f"📊 Weather: {temp}°C, {hum}% humidity, {rain}mm rain.\n"
            f"✅ {disease_info.get('prevention', 'Continue regular monitoring and balanced irrigation.')}\n"
            f"🌾 Fertilizer: {disease_info.get('fertilizer', 'Standard NPK based on crop stage.')}"
        )

    # --- Disease detected → crop-specific advice ---
    causes = disease_info.get("causes", [])
    cause_str = causes[0] if causes else "environmental stress"
    symptoms_list = disease_info.get("symptoms", [])
    symptom_str = ", ".join(symptoms_list[:3]) if symptoms_list else "visible leaf damage"

    severity_emoji = {"low": "🟡", "medium": "🟠", "high": "🔴"}.get(severity_category, "⚪")
    urgency = {
        "low": "Monitor over the next 5-7 days",
        "medium": "Take action within 48-72 hours",
        "high": "URGENT — treat within 24 hours to prevent major crop loss"
    }.get(severity_category, "Assess and act soon")

    medicine = disease_info.get("medicine", "Consult local agricultural expert.")
    prevention = disease_info.get("prevention", "Maintain field hygiene.")
    fertilizer = disease_info.get("fertilizer", "Balanced NPK application.")

    crops_str = f" (common in: {', '.join(matched_crops[:4])})" if matched_crops else ""

    advice = (
        f"🔬 **Diagnosis: {disease}** — {crop_display}{crops_str}\n"
        f"{severity_emoji} Severity: {severity_category.upper()} | {urgency}\n\n"
        f"{cv_note}"
        f"🧬 **Root Cause:** {cause_str}. {weather_cause} ({temp}°C, {hum}% humidity, {rain}mm rain).\n"
        f"🔎 **Look for:** {symptom_str}\n\n"
        f"💊 **Treatment:** {medicine}\n"
        f"🛡️ **Prevention:** {prevention}\n"
        f"🌾 **Fertilizer:** {fertilizer}"
    )

    # Add user-provided symptoms context if available
    if symptoms:
        advice += f"\n\n📝 **Your symptoms:** \"{symptoms}\" — these align with {disease} indicators."

    return advice


def get_chatgpt_advice(disease_name, severity_category, weather_data,
                       crop_class=None, symptoms=None, cv_features=None):
    """
    Connects to the OpenAI API to generate dynamic, contextual advice.
    Requires OPENAI_API_KEY environment variable.
    Falls back to smart crop-specific mock advice if no key is set.
    """
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        # Smart mock instead of generic "fungal disease" message
        return _build_smart_mock(
            disease_name, severity_category, weather_data,
            crop_class, symptoms, cv_features
        )

    # --- Real API call with enriched prompt ---
    crop_context = f"Crop Category: {crop_class}" if crop_class else "Crop: Unknown"
    symptom_context = f"Farmer-reported symptoms: {symptoms}" if symptoms else "No symptoms reported"
    cv_context = ""
    if cv_features:
        cv_context = f"Computer vision analysis: leaf color={cv_features.get('color','N/A')}, spots={cv_features.get('spots','N/A')}, pattern={cv_features.get('pattern','N/A')}"

    prompt = f"""
    You are an expert AI Agricultural Advisor for Indian farmers. A farmer has a crop with this diagnosis:
    - {crop_context}
    - Disease: {disease_name}
    - Severity: {severity_category}
    - Weather: {weather_data['temp']}°C, {weather_data['humidity']}% Humidity, {weather_data['rainfall']}mm Rain
    - {symptom_context}
    - {cv_context}

    Give crop-specific advice covering:
    1. Root cause of the disease for THIS crop type.
    2. Exact medicine/fungicide name and dosage.
    3. Immediate action steps with urgency timeline.
    4. Prevention tips for next season.
    Keep it under 6 sentences. Be specific to the crop — avoid generic advice.
    """

    try:
        import openai
        openai.api_key = api_key
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a helpful, crop-specific agricultural assistant for Indian farmers. Always mention exact medicine names and dosages."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=250,
            temperature=0.7
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"ChatGPT Error: {e}")
        # Fallback to smart mock on API failure too
        return _build_smart_mock(
            disease_name, severity_category, weather_data,
            crop_class, symptoms, cv_features
        )

# ==========================================
# WEEK 4: n8n / Google Sheets Integration
# ==========================================

def log_to_webhook(data_payload):
    """
    Sends the prediction output to an n8n (or Zapier) webhook,
    which will securely dump the data into Google Sheets for historical pattern analysis.
    Set your webhook URL in N8N_WEBHOOK_URL env variable.
    """
    webhook_url = os.getenv("N8N_WEBHOOK_URL")

    if not webhook_url:
        print("🛜 [n8n Webhook] Webhook URL not configured. Data not sent to cloud Sheets.")
        return False

    try:
        # data_payload will automatically include Month, Disease, Weather, Severity
        response = requests.post(webhook_url, json=data_payload, timeout=5)
        response.raise_for_status()
        print("✅ Data successfully synced to Google Sheets via n8n webhook.")
        return True
    except Exception as e:
        print(f"❌ Webhook Error: {e}")
        return False
