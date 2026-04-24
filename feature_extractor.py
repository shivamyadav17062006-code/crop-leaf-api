import cv2
import numpy as np

def extract_features(image_path):
    img = cv2.imread(image_path)
    if img is None:
        return {"color": "unknown", "spots": "none", "pattern": "normal"}

    img = cv2.resize(img, (224, 224))
    
    # Simple color detection based on BGR ordering
    avg_color = np.mean(img, axis=(0,1))
    
    # In OpenCV BGR format: 0=Blue, 1=Green, 2=Red
    if avg_color[1] > avg_color[2] and avg_color[1] > avg_color[0]:
        color = "green"
    elif avg_color[2] > avg_color[1] and avg_color[1] > avg_color[0] * 1.5:
        color = "yellow"
    else:
        color = "unknown"

    # Dummy spot detection
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 100, 255, cv2.THRESH_BINARY_INV)

    spot_pixels = np.sum(thresh > 0)

    if spot_pixels > 5000:
        spots = "brown"
    else:
        spots = "none"

    return {
        "color": color,
        "spots": spots,
        "pattern": "normal"
    }

def rule_based_cv_diagnosis(features):
    color = features.get("color")
    spots = features.get("spots")
    pattern = features.get("pattern")

    if color == "yellow" and spots == "brown":
        return "Early Blight"

    if color == "yellow" and spots == "none":
        return "Nitrogen Deficiency"

    if spots == "black" or spots == "dark":
        return "Leaf Spot Disease"

    if pattern == "powdery":
        return "Powdery Mildew"

    if spots == "holes":
        return "Pest Attack"

    return "Unknown"
