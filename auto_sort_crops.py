#!/usr/bin/env python3
"""
Auto Crop Sorter
Reads crop image filenames from Downloads, detects the crop type from the name,
and copies them into the correct Teachable Machine class folder.
"""

import os
import shutil
from pathlib import Path

# ─── CONFIGURATION ───────────────────────────────────────────────────────────
DOWNLOADS = Path("/Users/shivamyadav17062006gmail.com/Downloads")
DEST_ROOT = Path("/Users/shivamyadav17062006gmail.com/Desktop/crop_leaf.py/crop_leaf_dataset")

# ─── CROP → CLASS MAPPING ────────────────────────────────────────────────────
# Each keyword maps to one of the 5 class folders
CROP_MAP = {
    # ── 1. CEREAL / FOOD GRAINS ──────────────────────────────────────────────
    "cereal_foodgrains": [
        "rice", "wheat", "maize", "corn", "barley", "millet", "sorghum",
        "jowar", "bajra", "oat", "ragi", "foxtail", "finger millet",
        "moong", "urad", "masur", "tur", "arhar", "lentil", "gram", "sisal",
        "groundnut", "soyabean", "soya", "peas", "mustard", "sesame",
        "seasome", "saff", "safed", "sunflower", "linseed", "cumin",
        "coriander", "fenu", "fennel", "castor", "mesta", "sunnhemp",
    ],

    # ── 2. COMMERCIAL / CASH CROPS ───────────────────────────────────────────
    "commercial_cash": [
        "cotton", "sugarcane", "jute", "tobacco", "tea", "coffee", "hemp",
        "money", "cannibis", "cannabis",
        "rubber", "indigo", "betelvine", "betel",
    ],

    # ── 3. HORTICULTURE ──────────────────────────────────────────────────────
    "horticulture": [
        "tomato", "potato", "cabbage", "cauliflower", "caulliflower", "bhindi",
        "okra", "papaya", "custard", "guava", "watermelon",
        "mango", "banana", "apple", "grapes", "grape", "onion",
        "chilli", "chili", "brinjal", "eggplant", "carrot", "cucumber",
        "pineapple", "guava", "lemon", "pomo", "chiku", "peas",
        "jasmine", "marigold", "marigo", "lotus", "rose", "lavender",
        "laven",
    ],

    # ── 4. PLANTATION ────────────────────────────────────────────────────────
    "plantation": [
        "coconut", "oil palm", "areca", "cashew", "cocoa", "pepper",
        "black", "cardamom", "cardomom", "clove", "nutmeg", "arecanut",
        "vajiram", "blue", "chrysan", "cham", "chamomile", "chrysanthemum",
    ],

    # ── 5. MEDICINAL ─────────────────────────────────────────────────────────
    "medicinal": [
        "neem", "tulsi", "aloe", "turmeric", "ginger", "ashwagandha",
        "ashw", "mint", "brahmi", "amla", "gin", "gar", "safed musli",
        "giloy", "coriander", "fenu", "fennel", "jasmine", "lavender",
        "laven", "marigo", "lotus", "cumin",
    ],
}

# Build a flat lookup: keyword → class_folder
KEYWORD_TO_CLASS = {}
for class_folder, keywords in CROP_MAP.items():
    for kw in keywords:
        KEYWORD_TO_CLASS[kw.lower()] = class_folder

# ─── SKIP THESE FILES (non-crop images) ──────────────────────────────────────
SKIP_KEYWORDS = [
    "whatsapp", "screenshot", "chatgpt", "gemini", "royal enfield",
    "defender", "lungs", "logo", "icon", "diagram", "background",
    "hero_image", "mymaza", "mybackground", "webflow", "newton",
    "box", "ravi", "sofiya", "water", "img_", "d1", "d2", "d3",
    "d4", "d5", "d6", "d7", "d8", "d9", "d10", "22.jpg", "100.jpg",
    "101.jpg", "3.jpeg", "id.", "894b", "79e0", "crop.jpg",
]

# ─── HELPERS ─────────────────────────────────────────────────────────────────
def detect_class(filename: str):
    """Return class folder name or None if no match."""
    name_lower = filename.lower()

    # Check skip list first
    for skip in SKIP_KEYWORDS:
        if skip in name_lower:
            return None

    # Match against keywords (longest match wins)
    best_kw = None
    for kw in sorted(KEYWORD_TO_CLASS.keys(), key=len, reverse=True):
        if kw in name_lower:
            best_kw = kw
            break

    return KEYWORD_TO_CLASS.get(best_kw)


def sort_images():
    matched   = {}   # class → list of files
    unmatched = []   # files we couldn't classify
    counters  = {c: 1 for c in CROP_MAP}

    # Collect candidate image files in Downloads (top-level only)
    exts = {".jpg", ".jpeg", ".png"}
    candidates = [
        f for f in DOWNLOADS.iterdir()
        if f.is_file() and f.suffix.lower() in exts
    ]

    print(f"\n🔍 Found {len(candidates)} image files in Downloads\n")

    for img in sorted(candidates):
        cls = detect_class(img.name)
        matched.setdefault(cls, []).append(img)

    # ── Copy matched files ────────────────────────────────────────────────────
    print("="*60)
    print("SORTING & COPYING IMAGES")
    print("="*60)

    for cls, files in matched.items():
        if cls is None:
            unmatched = files
            continue

        dest_folder = DEST_ROOT / cls
        dest_folder.mkdir(parents=True, exist_ok=True)

        for img in files:
            new_name = f"{cls}_{counters[cls]:03d}{img.suffix.lower()}"
            dest = dest_folder / new_name
            shutil.copy2(img, dest)
            print(f"  ✓  {img.name:40s}  →  {cls}/{new_name}")
            counters[cls] += 1

    # ── Report ────────────────────────────────────────────────────────────────
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    total = 0
    for cls in CROP_MAP:
        count = counters[cls] - 1
        total += count
        status = "✓" if count >= 20 else f"⚠  (need {20 - count} more)" if count > 0 else "✗  EMPTY"
        print(f"  {cls:25s}  {count:3d} images   {status}")

    print(f"\n  Total copied : {total}")

    if unmatched:
        print(f"\n⚠  {len(unmatched)} files could NOT be classified (skipped):")
        for f in unmatched:
            print(f"     • {f.name}")

    print("="*60)


if __name__ == "__main__":
    sort_images()
