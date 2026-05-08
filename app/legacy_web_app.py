import os
import numpy as np
import tensorflow as tf
from flask import Flask, render_template, request, jsonify
from PIL import Image

app = Flask(__name__, template_folder='../template', static_folder='../template/assets')

# Configuration
MODEL_PATH = 'models/resnet50_transfer.keras' # Defaulting to ResNet50 as the recommended model placeholder
IMAGE_SIZE = (224, 224)

# Load Model (wrapped in try-except in case training hasn't finished)
try:
    print(f"Loading recommended model from {MODEL_PATH}...")
    model = tf.keras.models.load_model(MODEL_PATH)
    # Define classes based on the PlantVillage dataset
    CLASS_NAMES = ['Pepper__bell___Bacterial_spot', 'Pepper__bell___healthy', 'Potato___Early_blight', 
                   'Potato___Late_blight', 'Potato___healthy', 'Tomato_Bacterial_spot', 'Tomato_Early_blight', 
                   'Tomato_Late_blight', 'Tomato_Leaf_Mold', 'Tomato_Septoria_leaf_spot', 
                   'Tomato_Spider_mites_Two_spotted_spider_mite', 'Tomato__Target_Spot', 
                   'Tomato__Tomato_YellowLeaf__Curl_Virus', 'Tomato__Tomato_mosaic_virus', 'Tomato_healthy']
    print("Model loaded successfully.")
except Exception as e:
    print(f"Warning: Could not load model. Error: {e}")
    model = None
    CLASS_NAMES = []

def preprocess_image(image_file):
    """Reads, resizes, and prepares an image for inference."""
    img = Image.open(image_file)
    if img.mode != 'RGB':
        img = img.convert('RGB')
    img = img.resize(IMAGE_SIZE)
    img_array = tf.keras.preprocessing.image.img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0)
    # The models handle Rescaling(1./255) internally as defined in Phase 3
    return img_array

@app.route('/')
def dashboard():
    return render_template('dashboard.html')

@app.route('/predict', methods=['POST'])
def predict():
    if model is None:
        return jsonify({'error': 'Model not loaded. Ensure training is complete.'}), 500
        
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'Empty file selected'}), 400

    try:
        # Preprocess and Predict
        processed_image = preprocess_image(file)
        predictions = model.predict(processed_image)
        predicted_class_idx = np.argmax(predictions[0])
        confidence = float(np.max(predictions[0]))
        
        predicted_label = CLASS_NAMES[predicted_class_idx]
        
        # Format the output slightly better for UI
        formatted_label = predicted_label.replace('___', ' - ').replace('__', ' ').replace('_', ' ')

        return jsonify({
            'prediction': formatted_label,
            'confidence': round(confidence * 100, 2),
            'raw_label': predicted_label
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
