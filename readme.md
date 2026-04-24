# Crop Leaf Classification Dataset for Google Teachable Machine

## 📊 Dataset Overview

This dataset is designed for training a crop leaf classification model using Google Teachable Machine.

- **Total Images**: 100 images
- **Number of Classes**: 5
- **Images per Class**: 20
- **Image Format**: JPG/JPEG

## 🗂️ Dataset Structure

```
crop_leaf_dataset/
├── cereal_foodgrains/          (20 images)
│   ├── cereal_foodgrains_001.jpg
│   ├── cereal_foodgrains_002.jpg
│   └── ... (up to 020)
├── commercial_cash/            (20 images)
│   ├── commercial_cash_001.jpg
│   ├── commercial_cash_002.jpg
│   └── ... (up to 020)
├── horticulture/               (20 images)
│   ├── horticulture_001.jpg
│   ├── horticulture_002.jpg
│   └── ... (up to 020)
├── plantation/                 (20 images)
│   ├── plantation_001.jpg
│   ├── plantation_002.jpg
│   └── ... (up to 020)
└── medicinal/                  (20 images)
    ├── medicinal_001.jpg
    ├── medicinal_002.jpg
    └── ... (up to 020)
```

## 🌾 Class Descriptions

### 1. Cereal/Food Grains Crops (cereal_foodgrains)
Leaves from cereal and food grain crops including:
- Rice (Oryza sativa)
- Wheat (Triticum aestivum)
- Maize/Corn (Zea mays)
- Barley (Hordeum vulgare)
- Millets (Pearl, Finger, Foxtail)
- Sorghum (Jowar)
- Oats (Avena sativa)

### 2. Commercial/Cash Crops (commercial_cash)
Leaves from commercial and cash crops including:
- Cotton (Gossypium)
- Sugarcane (Saccharum officinarum)
- Jute (Corchorus)
- Tobacco (Nicotiana tabacum)
- Tea (Camellia sinensis)
- Coffee (Coffea arabica)
- Rubber (Hevea brasiliensis)

### 3. Horticulture Crops (horticulture)
Leaves from horticultural crops including fruits and vegetables:
- Tomato (Solanum lycopersicum)
- Potato (Solanum tuberosum)
- Cabbage (Brassica oleracea)
- Cauliflower (Brassica oleracea)
- Mango (Mangifera indica)
- Banana (Musa)
- Apple (Malus domestica)
- Grapes (Vitis vinifera)

### 4. Plantation Crops (plantation)
Leaves from plantation crops including:
- Coconut (Cocos nucifera)
- Oil Palm (Elaeis guineensis)
- Areca Nut (Areca catechu)
- Cashew (Anacardium occidentale)
- Cocoa (Theobroma cacao)
- Black Pepper (Piper nigrum)
- Cardamom (Elettaria cardamomum)

### 5. Medicinal Crops (medicinal)
Leaves from medicinal and aromatic plants including:
- Aloe Vera (Aloe barbadensis)
- Tulsi/Holy Basil (Ocimum sanctum)
- Neem (Azadirachta indica)
- Turmeric (Curcuma longa)
- Ginger (Zingiber officinale)
- Ashwagandha (Withania somnifera)
- Mint (Mentha)

## 📸 Image Collection Guidelines

### Quality Requirements
- **Resolution**: Minimum 224x224 pixels (recommended 512x512 or higher)
- **Format**: JPG, JPEG, or PNG
- **File size**: Keep under 5MB per image for easier upload

### Photography Tips
1. **Lighting**: Use natural daylight; avoid harsh shadows
2. **Background**: Plain or natural background; avoid clutter
3. **Focus**: Clear, sharp images showing leaf details
4. **Distance**: Close-up shots that fill the frame
5. **Angles**: Mix of top view, bottom view, and side views
6. **Variety**: Include different:
   - Growth stages (young, mature)
   - Leaf sizes
   - Health conditions (healthy and slightly damaged)
   - Time of day (different lighting conditions)

## 🚀 Setting Up Your Dataset

### Method 1: Using the Python Script

1. Run the organizer script:
```bash
python organize_crop_dataset.py
```

2. This will create the folder structure automatically

3. Place your images in the appropriate folders

4. Validate your dataset:
```python
python -c "from organize_crop_dataset import validate_dataset; validate_dataset('crop_leaf_dataset')"
```

### Method 2: Manual Setup

1. Create the folder structure manually as shown above

2. Rename your images following the naming convention:
   - `cereal_foodgrains_001.jpg` to `cereal_foodgrains_020.jpg`
   - `commercial_cash_001.jpg` to `commercial_cash_020.jpg`
   - And so on for all classes

3. Place exactly 20 images in each folder

## 🤖 Training with Google Teachable Machine

### Step-by-Step Instructions

1. **Go to Teachable Machine**
   - Visit: https://teachablemachine.withgoogle.com/
   - Click "Get Started"

2. **Create Image Project**
   - Select "Image Project"
   - Choose "Standard image model"

3. **Set Up Classes**
   - Create 5 classes with these exact names:
     - `cereal_foodgrains`
     - `commercial_cash`
     - `horticulture`
     - `plantation`
     - `medicinal`

4. **Upload Images**
   - For each class, click "Upload" → "Choose images from files"
   - Select all 20 images from the corresponding folder
   - Repeat for all 5 classes

5. **Configure Training**
   - **Epochs**: 50-100 (start with 50)
   - **Batch size**: 16
   - **Learning rate**: 0.001

6. **Train Model**
   - Click "Train Model"
   - Wait for training to complete (5-15 minutes)

7. **Test Your Model**
   - Use the webcam or upload test images
   - Check accuracy on each class

8. **Export Model**
   Choose your export format:
   - **TensorFlow.js**: For web applications
   - **TensorFlow Lite**: For mobile apps (Android/iOS)
   - **TensorFlow**: For Python applications

## 📈 Improving Model Performance

### If Accuracy is Low:

1. **Add more images**: Collect additional samples (30-50 per class)
2. **Increase diversity**: Include more variations in lighting, angles, backgrounds
3. **Balance classes**: Ensure equal number of images per class
4. **Clean data**: Remove blurry, mislabeled, or low-quality images
5. **Adjust training**: Increase epochs to 100-200
6. **Data augmentation**: Enable in Teachable Machine advanced settings

### Best Practices:

- ✅ Use consistent image quality across all classes
- ✅ Include edge cases and variations
- ✅ Test with images not in training set
- ✅ Document which crops are in which images
- ✅ Keep backup of original images

## 📁 Files Included

1. **crop_leaf_dataset_structure.json**: Complete dataset metadata
2. **crop_leaf_dataset_list.csv**: Spreadsheet-friendly list
3. **organize_crop_dataset.py**: Python script for organization
4. **README.md**: This file with instructions

## 🔧 Troubleshooting

### Common Issues:

**Problem**: Images won't upload to Teachable Machine
- **Solution**: Ensure images are under 5MB, try converting to JPG

**Problem**: Model confuses certain classes
- **Solution**: These classes might have similar leaf structures; add more distinctive examples

**Problem**: Low accuracy overall
- **Solution**: Check image quality, ensure good lighting, increase dataset size

## 📞 Support

For issues with:
- **Google Teachable Machine**: Visit https://teachablemachine.withgoogle.com/faq
- **Dataset organization**: Check the organize_crop_dataset.py script
- **Image collection**: Review the guidelines in this README

## 📝 License & Attribution

When using this dataset structure:
- Ensure you have rights to all collected images
- Document sources of images
- Consider adding attribution if using public datasets
- Follow ethical guidelines for AI/ML projects

## 🎯 Next Steps

1. ✅ Set up folder structure
2. ✅ Collect and organize 100 leaf images
3. ✅ Validate dataset completeness
4. ✅ Train model on Teachable Machine
5. ✅ Test and evaluate model
6. ✅ Export for deployment
7. ✅ Integrate into your application

Good luck with your crop leaf classification project! 🌱🤖