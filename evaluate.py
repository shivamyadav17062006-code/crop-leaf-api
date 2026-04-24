#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════╗
║   Rule-Based Disease Diagnosis Engine        ║
║   + ML Model Evaluation (Accuracy/F1/etc.)   ║
╚══════════════════════════════════════════════╝

Usage:
  python3 evaluate.py          → runs demo evaluation
  python3 evaluate.py diagnose → runs interactive rule engine
"""

import json
import sys
from pathlib import Path

# ── Try importing sklearn for metrics ─────────────────────────────────────────
try:
    from sklearn.metrics import (
        accuracy_score, precision_score, recall_score,
        f1_score, confusion_matrix, classification_report
    )
    SKLEARN = True
except ImportError:
    SKLEARN = False
    print("⚠  sklearn not found. Run: pip3 install scikit-learn")

# ─────────────────────────────────────────────────────────────────────────────
# 1.  KNOWLEDGE MAP  (loaded from knowledge_map.json)
# ─────────────────────────────────────────────────────────────────────────────
KM_PATH = Path(__file__).parent / "knowledge_map.json"

def load_knowledge_map():
    if KM_PATH.exists():
        with open(KM_PATH) as f:
            return json.load(f)
    return {}

# ─────────────────────────────────────────────────────────────────────────────
# 2.  RULE ENGINE
# ─────────────────────────────────────────────────────────────────────────────
RULES = [
    # (condition_fn,  disease_name,  crop_class)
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
    (lambda s: "no symptoms" in s or "healthy" in s,        "Healthy",            "unknown"),
]


def diagnose(symptoms_input: str) -> dict:
    """
    Given a free-text symptoms string, return diagnosis dict.
    symptoms_input example: "brown spots, yellow halo, concentric rings"
    """
    s = symptoms_input.lower()

    for condition, disease, crop_class in RULES:
        if condition(s):
            # Look up knowledge map for extra info
            km = load_knowledge_map()
            info = {}
            for class_data in km.values():
                if disease in class_data.get("diseases", {}):
                    info = class_data["diseases"][disease]
                    break

            treatment = info.get("medicine") or info.get("treatment") or "N/A"
            prevention = info.get("prevention") or "N/A"

            return {
                "disease":   disease,
                "crop_class": crop_class,
                "severity":  info.get("severity", "unknown"),
                "treatment": treatment,
                "prevention": prevention,
            }

    return {"disease": "Unknown", "crop_class": "unknown",
            "severity": "unknown", "treatment": [], "prevention": []}


def print_diagnosis(result: dict):
    sev_color = {"high": "🔴", "medium": "🟡", "low": "🟢", "none": "✅", "unknown": "⚪"}.get(result["severity"], "⚪")

    print(f"\n  🌿 Disease      : {result['disease']}")
    print(f"  📦 Crop Class   : {result['crop_class']}")
    print(f"  {sev_color} Severity     : {result['severity'].upper()}")
    if result.get("treatment"):
        print(f"  💊 Treatment    :")
        t_data = result["treatment"]
        if isinstance(t_data, str):
            print(f"       • {t_data}")
        else:
            for t in t_data: print(f"       • {t}")
            
    if result.get("prevention"):
        print(f"  🛡️  Prevention   :")
        p_data = result["prevention"]
        if isinstance(p_data, str):
            print(f"       • {p_data}")
        else:
            for p in p_data: print(f"       • {p}")


# ─────────────────────────────────────────────────────────────────────────────
# 3.  ML EVALUATION
# ─────────────────────────────────────────────────────────────────────────────
# Replace these with real model outputs from predict.py
DEMO_TRUE = [
    "cereal_foodgrains", "cereal_foodgrains", "horticulture",
    "horticulture", "plantation", "plantation",
    "medicinal", "medicinal", "commercial_cash", "commercial_cash"
]
DEMO_PRED = [
    "cereal_foodgrains", "horticulture",   "horticulture",
    "horticulture",      "plantation",     "medicinal",
    "medicinal",         "medicinal",      "commercial_cash", "cereal_foodgrains"
]


def run_evaluation(y_true=None, y_pred=None):
    y_true = y_true or DEMO_TRUE
    y_pred = y_pred or DEMO_PRED

    print("\n" + "="*55)
    print("  ML MODEL EVALUATION REPORT")
    print("="*55)
    print(f"  Samples : {len(y_true)}")

    if not SKLEARN:
        # Manual accuracy
        correct = sum(1 for t, p in zip(y_true, y_pred) if t == p)
        acc = correct / len(y_true)
        print(f"  Accuracy (manual) : {acc:.4f}  ({acc*100:.1f}%)")
        print("  ⚠  Install scikit-learn for full metrics: pip3 install scikit-learn")
        return

    acc  = accuracy_score(y_true, y_pred)
    prec = precision_score(y_true, y_pred, average='macro', zero_division=0)
    rec  = recall_score(y_true, y_pred, average='macro', zero_division=0)
    f1   = f1_score(y_true, y_pred, average='macro', zero_division=0)

    print(f"\n  {'Metric':<20} {'Score':>8}  {'%':>7}")
    print(f"  {'-'*38}")
    print(f"  {'Accuracy':<20} {acc:>8.4f}  {acc*100:>6.1f}%")
    print(f"  {'Precision (macro)':<20} {prec:>8.4f}  {prec*100:>6.1f}%")
    print(f"  {'Recall (macro)':<20} {rec:>8.4f}  {rec*100:>6.1f}%")
    print(f"  {'F1 Score (macro)':<20} {f1:>8.4f}  {f1*100:>6.1f}%")

    print("\n" + "="*55)
    print("  CLASSIFICATION REPORT")
    print("="*55)
    print(classification_report(y_true, y_pred, zero_division=0))

    print("="*55)
    print("  CONFUSION MATRIX")
    print("="*55)
    labels = sorted(set(y_true + y_pred))
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    header = f"{'':22}" + "".join(f"{l[:8]:>10}" for l in labels)
    print(f"  {header}")
    for i, row in enumerate(cm):
        print(f"  {labels[i][:20]:22}" + "".join(f"{v:>10}" for v in row))
    print("="*55)

    # Interpretation
    print(f"\n  {'✅' if acc >= 0.8 else '⚠️ '} Accuracy is {'GOOD (≥80%)' if acc >= 0.8 else 'LOW – collect more diverse images'}")
    print(f"  {'✅' if f1 >= 0.75 else '⚠️ '} F1 Score is {'GOOD (≥75%)' if f1 >= 0.75 else 'LOW – some classes may be underrepresented'}")
    print()


# ─────────────────────────────────────────────────────────────────────────────
# 4.  FULL PIPELINE DEMO
# ─────────────────────────────────────────────────────────────────────────────
def full_pipeline_demo():
    print("\n" + "="*55)
    print("  FULL AI PIPELINE DEMO")
    print("  Leaf Image → Symptoms → Rule Engine → Treatment")
    print("="*55)

    test_cases = [
        "brown spots, yellow halo, concentric rings",
        "white powder on surface",
        "orange pustules on leaves",
        "curled leaves, stunted growth",
        "rotting crown bud, foul smell",
        "no symptoms, healthy leaf",
    ]

    for i, symptoms in enumerate(test_cases, 1):
        print(f"\n  [{i}] Symptoms: {symptoms}")
        result = diagnose(symptoms)
        print_diagnosis(result)


# ─────────────────────────────────────────────────────────────────────────────
# 5.  MAIN
# ─────────────────────────────────────────────────────────────────────────────
def interactive_mode():
    print("\n🌿 Rule-Based Crop Disease Diagnoser — Interactive Mode")
    print("   Type symptom keywords (e.g. 'brown spots, yellow halo')")
    print("   Type 'exit' to quit\n")
    while True:
        symptoms = input("  Symptoms: ").strip()
        if symptoms.lower() in ("exit", "quit", "q"):
            break
        result = diagnose(symptoms)
        print_diagnosis(result)
        print()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "diagnose":
        interactive_mode()
    else:
        run_evaluation()
        full_pipeline_demo()
