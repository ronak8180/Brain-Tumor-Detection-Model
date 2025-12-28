import os
import numpy as np
import tensorflow as tf
from flask import Flask, request, render_template, jsonify
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
from tensorflow.keras.applications.resnet50 import preprocess_input

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Load the trained model
MODEL_PATH = 'brain_tumor_resnet50_final.keras'
model = load_model(MODEL_PATH)

# Class names as per the training notebook
CLASS_NAMES = ['glioma', 'meningioma', 'notumor', 'pituitary']

# Detailed information about each tumor type
TUMOR_INFO = {
    'glioma': {
        'title': 'Glioma',
        'description': 'A type of tumor that occurs in the brain and spinal cord.',
        'details': 'Gliomas begin in the gluey supportive cells (glial cells) that surround nerve cells and help them function.',
        'symptoms': 'Headaches, seizures, cognitive decline, personality changes, and physical weakness.',
        'imaging': 'Commonly shows ill-defined margins and varying degrees of contrast enhancement on MRI.',
        'treatment': 'Primary treatments include surgical resection, followed by radiation therapy and chemotherapy.'
    },
    'meningioma': {
        'title': 'Meningioma',
        'description': 'A tumor that arises from the membranes surrounding your brain and spinal cord.',
        'details': 'Most are noncancerous (benign) and grow slowly from the meninges.',
        'symptoms': 'Vision changes, hearing loss, memory issues, and limb weakness.',
        'imaging': 'Typically appears as a well-circumscribed, dural-based mass with uniform contrast enhancement.',
        'treatment': 'Management ranges from observation to surgical removal and radiation therapy.'
    },
    'notumor': {
        'title': 'No Tumor Detected',
        'description': 'The classification indicates that no brain tumor was detected in the scan.',
        'details': 'The scan appears consistent with normal brain tissue in the context of this model.',
        'symptoms': 'No symptoms related to brain tumors were identified in this analysis.',
        'imaging': 'MRI shows normal intracranial anatomy with no evidence of abnormal mass or edema.',
        'treatment': 'Standard wellness monitoring and regular health checkups are recommended.'
    },
    'pituitary': {
        'title': 'Pituitary Tumor',
        'description': 'Abnormal growths that develop in your pituitary gland.',
        'details': 'These tumors can affect the hormones that regulate important body functions.',
        'symptoms': 'Hormonal imbalances, vision loss (bitemporal hemianopsia), and persistent headaches.',
        'imaging': 'Identified as a sellar or suprasellar mass often displacing the optic chiasm.',
        'treatment': 'Hormonal medication, endoscopic surgery, and targeted radiation are common paths.'
    }
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if file:
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(file_path)

        # Preprocess the image
        img = image.load_img(file_path, target_size=(224, 224))
        img_array = image.img_to_array(img)
        img_array = np.expand_dims(img_array, axis=0)
        img_array = preprocess_input(img_array)

        # Make prediction
        preds = model.predict(img_array)
        class_idx = np.argmax(preds[0])
        confidence = float(np.max(preds[0]))
        result_class = CLASS_NAMES[class_idx]
        
        info = TUMOR_INFO.get(result_class, {})

        return jsonify({
            'class': result_class,
            'title': info.get('title'),
            'description': info.get('description'),
            'details': info.get('details'),
            'symptoms': info.get('symptoms'),
            'imaging': info.get('imaging'),
            'treatment': info.get('treatment'),
            'confidence': round(confidence * 100, 2),
            'image_url': '/' + file_path.replace('\\', '/')
        })

if __name__ == '__main__':
    app.run(debug=True)
