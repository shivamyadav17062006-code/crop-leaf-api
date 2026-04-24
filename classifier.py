import os
import numpy as np
from PIL import Image, ImageOps

class LeafClassifier:
    def __init__(self, model_path=None, labels_path=None):
        base_path = os.path.dirname(os.path.abspath(__file__))
        self.model_path = model_path or os.path.join(base_path, "keras_Model.h5")
        self.labels_path = labels_path or os.path.join(base_path, "labels.txt")
        self.model = None
        self.class_names = []
        self.simulation_mode = False
        self._load_resources()

    def _load_resources(self):
        # We only try to import tensorflow here to allow the class to be instantiated 
        # even if TF is not working (for simulation mode)
        try:
            from tensorflow.keras.models import load_model
            if os.path.exists(self.model_path) and os.path.exists(self.labels_path):
                self.model = load_model(self.model_path, compile=False)
                self.class_names = [line.strip().split(" ", 1)[-1] for line in open(self.labels_path, "r").readlines()]
                print("✅ ML Model loaded successfully.")
            else:
                self.simulation_mode = True
                self.class_names = ["cereal_foodgrains", "commercial_cash", "horticulture", "plantation", "medicinal"]
                print("⚠ Model files missing. Running in SIMULATION MODE.")
        except Exception as e:
            self.simulation_mode = True
            self.class_names = ["cereal_foodgrains", "commercial_cash", "horticulture", "plantation", "medicinal"]
            print(f"⚠ Error loading Keras model: {e}. Running in SIMULATION MODE.")

    def predict(self, image_path):
        if self.simulation_mode:
            # Return a random result from class names for simulation
            import random
            idx = random.randint(0, len(self.class_names)-1)
            scores = [random.random() for _ in range(len(self.class_names))]
            sum_scores = sum(scores)
            normalized_scores = [s/sum_scores for s in scores]
            return self.class_names[idx], normalized_scores[idx], {self.class_names[i]: normalized_scores[i] for i in range(len(self.class_names))}

        # Real Prediction
        try:
            print(f"📸 Loading image for prediction: {image_path}")
            image = Image.open(image_path).convert("RGB")
            # Using simple resize as requested
            image = image.resize((224, 224))
            image_array = np.asarray(image)
            
            # Normalization as requested: / 255.0
            normalized_image = image_array.astype(np.float32) / 255.0
            
            data = np.ndarray(shape=(1, 224, 224, 3), dtype=np.float32)
            data[0] = normalized_image
            
            print("🧠 Running model.predict...")
            prediction = self.model.predict(data, verbose=0)
            index = np.argmax(prediction)
            
            confidence = float(prediction[0][index])
            print(f"✅ Prediction complete: {self.class_names[index]} ({confidence:.2f})")
            
            all_scores = {self.class_names[i]: float(prediction[0][i]) for i in range(len(self.class_names))}
            return self.class_names[index], confidence, all_scores
        except Exception as e:
            print(f"❌ Prediction error: {str(e)}")
            return "Error", 0.0, {}
