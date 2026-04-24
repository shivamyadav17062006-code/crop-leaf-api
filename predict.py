import sys
import os
import numpy as np
from PIL import Image, ImageOps
from tensorflow.keras.models import load_model

# Load model and labels
model = load_model("keras_Model.h5", compile=False)
# Fix: handles labels like "0 cereal_foodgrains" → strips index prefix
class_names = [line.strip().split(" ", 1)[-1] for line in open("labels.txt", "r").readlines()]

# Prepare input array
data = np.ndarray(shape=(1, 224, 224, 3), dtype=np.float32)

def predict_image(image_path):
    image = Image.open(image_path).convert("RGB")
    image = ImageOps.fit(image, (224, 224), Image.Resampling.LANCZOS)

    image_array = np.asarray(image)
    normalized_image = (image_array.astype(np.float32) / 127.5) - 1

    data[0] = normalized_image

    prediction = model.predict(data, verbose=0)
    index = np.argmax(prediction)

    class_name = class_names[index]
    confidence = prediction[0][index]

    print(f"{image_path} → {class_name} ({confidence:.2f})")

# ---------- MODES ----------

# 1. If argument given
if len(sys.argv) > 1:
    path = sys.argv[1]

    # If it's a file
    if os.path.isfile(path):
        predict_image(path)

    # If it's a folder
    elif os.path.isdir(path):
        for file in os.listdir(path):
            if file.lower().endswith((".jpg", ".png", ".jpeg")):
                predict_image(os.path.join(path, file))

    else:
        print("❌ Invalid path")

# 2. Interactive mode
else:
    while True:
        path = input("Enter image path (or 'exit'): ")

        if path.lower() == "exit":
            break

        if os.path.isfile(path):
            predict_image(path)
        else:
            print("❌ File not found")
