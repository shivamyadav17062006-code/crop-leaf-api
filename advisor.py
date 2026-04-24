import json
import os
from pathlib import Path

KM_PATH = Path(__file__).parent / "knowledge_map.json"

def load_knowledge_map():
    if KM_PATH.exists():
        with open(KM_PATH) as f:
            return json.load(f)
    return {}

def get_rules():
    # Returns a list of (condition_fn, disease_name, crop_class)
    return [
        (lambda s: "brown spots" in s and "yellow halo" in s,   "Early Blight",       "horticulture"),
        (lambda s: "brown spots" in s and "concentric" in s,    "Early Blight",       "horticulture"),
        (lambda s: "dark lesions" in s and "white mold" in s,   "Late Blight",        "horticulture"),
        (lambda s: "water soaked" in s and "rapid spread" in s, "Late Blight",        "horticulture"),
        (lambda s: "white powder" in s,                          "Powdery Mildew",     "horticulture"),
        (lambda s: "orange pustules" in s,                       "Rust",               "cereal_foodgrains"),
        (lambda s: "rust patches" in s,                          "Rust",               "cereal_foodgrains"),
        (lambda s: "grey lesions" in s and "diamond" in s,      "Blast",              "cereal_foodgrains"),
        (lambda s: "neck rot" in s,                              "Blast",              "cereal_foodgrains"),
        (lambda s: "curled leaves" in s and "stunted" in s,     "Leaf Curl",          "commercial_cash"),
        (lambda s: "red tissue" in s and "sour" in s,           "Red Rot",            "commercial_cash"),
        (lambda s: "rotting crown" in s or "foul smell" in s,   "Bud Rot",            "plantation"),
        (lambda s: "tip dieback" in s or "gum exudate" in s,    "Die Back",           "plantation"),
        (lambda s: "circular spots" in s and "premature" in s,  "Leaf Spot",          "medicinal"),
        (lambda s: "wilting" in s and "soft rhizome" in s,      "Rhizome Rot",        "medicinal"),
    ]

def diagnose(symptoms_input, crop_class=None):
    km = load_knowledge_map()
    
    # Healthy case
    if not symptoms_input or "no symptoms" in symptoms_input.lower() or "healthy" in symptoms_input.lower():
        # Prefer the provided crop_class to find the 'Healthy' entry
        c_class = crop_class if crop_class and crop_class in km else "horticulture"
        info = km.get(c_class, {}).get("diseases", {}).get("Healthy", {})
        return {
            "disease": "Healthy",
            "crop_class": c_class,
            "severity": "none",
            "medicine": info.get("medicine", "No treatment needed."),
            "prevention": info.get("prevention", "Maintain regular care."),
            "fertilizer": info.get("fertilizer", "N/A"),
            "hindi_advice": info.get("hindi_advice", "फसल स्वस्थ है।")
        }
        
    s = symptoms_input.lower()
    rules = get_rules()

    for condition, disease, r_crop_class in rules:
        # If crop_class is provided by ML, we prefer rules that match it
        # BUT if no match, we still allow rule-based discovery across other classes
        if crop_class and crop_class != "unknown" and r_crop_class != crop_class:
            continue 
            
        if condition(s):
            class_data = km.get(r_crop_class, {})
            info = class_data.get("diseases", {}).get(disease, {})
            
            return {
                "disease":   disease,
                "crop_class": r_crop_class,
                "severity":  info.get("severity", "unknown"),
                "medicine":  info.get("medicine", "N/A"),
                "prevention": info.get("prevention", "N/A"),
                "fertilizer": info.get("fertilizer", "N/A"),
                "hindi_advice": info.get("hindi_advice", "सलाह उपलब्ध नहीं है")
            }

    # Final fallback if symptoms provided but no rule matched
    return {
        "disease": "Undetermined", 
        "crop_class": crop_class or "unknown",
        "severity": "unknown", 
        "medicine": "Consult an agricultural expert for specific symptoms.", 
        "prevention": "Maintain soil hygiene.",
        "fertilizer": "Check soil pH and nutrient levels.",
        "hindi_advice": "विशेषज्ञ से सलाह लें और खेत की स्वच्छता बनाए रखें।"
    }
