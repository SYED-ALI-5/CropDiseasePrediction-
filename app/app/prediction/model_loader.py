import os
import json
import numpy as np
from PIL import Image

_model_cache = {}
MODELS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../models'))

def get_available_models():
    from ..models.model_config import ModelConfig
    from ..extensions import db
    
    models = []
    if not os.path.exists(MODELS_DIR):
        return models
        
    valid_exts = ['.keras', '.pkl', '.pt', '.pth']
    db_configs = {c.model_filename: c for c in ModelConfig.query.all()}
    
    for filename in os.listdir(MODELS_DIR):
        ext = os.path.splitext(filename)[1].lower()
        if ext in valid_exts:
            if filename not in db_configs:
                display_name = filename.replace(ext, '').replace('_', ' ').title()
                new_config = ModelConfig(model_filename=filename, display_name=display_name, is_enabled=True)
                db.session.add(new_config)
                db.session.commit()
                db_configs[filename] = new_config
                
            config = db_configs[filename]
            if config.is_enabled:
                models.append({
                    'name': filename,
                    'filename': filename,
                    'extension': ext,
                    'display_name': config.display_name
                })
    return models

def load_model(model_filename):
    if model_filename in _model_cache:
        return _model_cache[model_filename]
        
    model_path = os.path.join(MODELS_DIR, model_filename)
    ext = os.path.splitext(model_filename)[1].lower()
    
    model = None
    if ext in ['.keras']:
        import tensorflow as tf
        model = tf.keras.models.load_model(model_path)
    elif ext == '.pkl':
        import joblib
        model = joblib.load(model_path)
    elif ext in ['.pt', '.pth']:
        import torch
        model = torch.load(model_path)
        model.eval()
        
    if model:
        _model_cache[model_filename] = model
    return model

def predict(model, image_path, model_filename):
    # Load class indices
    indices_path = os.path.join(MODELS_DIR, 'class_indices.json')
    class_labels = {}
    if os.path.exists(indices_path):
        with open(indices_path, 'r') as f:
            indices = json.load(f)
            # JSON keys are strings, values are indices. We need mapping from int to label
            # Assuming format: {"Healthy": 0, "Rust": 1}
            class_labels = {int(v): str(k) for k, v in indices.items()}
            
    # Preprocess
    img = Image.open(image_path).convert('RGB')
    img = img.resize((224, 224))
    img_array = np.array(img) / 255.0
    
    ext = os.path.splitext(model_filename)[1].lower()
    predicted_class_label = "Unknown"
    confidence = 0.0
    
    if ext in ['.keras']:
        img_array = np.expand_dims(img_array, axis=0)
        predictions = model.predict(img_array)[0]
        class_idx = int(np.argmax(predictions))
        confidence = float(predictions[class_idx])
        predicted_class_label = class_labels.get(class_idx, f"Class {class_idx}")
        
    elif ext == '.pkl':
        # Flatten for sklearn
        img_array = img_array.flatten().reshape(1, -1)
        pred = model.predict(img_array)
        class_idx = int(pred[0])
        if hasattr(model, 'predict_proba'):
            proba = model.predict_proba(img_array)[0]
            confidence = float(np.max(proba))
        else:
            confidence = 1.0
        predicted_class_label = class_labels.get(class_idx, f"Class {class_idx}")
        
    elif ext in ['.pt', '.pth']:
        import torch
        img_tensor = torch.tensor(img_array, dtype=torch.float32).permute(2, 0, 1).unsqueeze(0)
        with torch.no_grad():
            outputs = model(img_tensor)
            probs = torch.nn.functional.softmax(outputs, dim=1)
            conf, preds = torch.max(probs, 1)
            class_idx = preds.item()
            confidence = conf.item()
            predicted_class_label = class_labels.get(class_idx, f"Class {class_idx}")
            
    return predicted_class_label, confidence
