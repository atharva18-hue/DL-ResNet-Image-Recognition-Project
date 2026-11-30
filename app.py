# app.py

from flask import Flask, request, jsonify, send_from_directory
from backend.infer import predict, load_model
from PIL import Image

app = Flask(__name__)

# Load model
checkpoint_path = "backend/checkpoint.pth"
model, device = load_model(checkpoint_path)

@app.route('/')
def index():
    return send_from_directory('frontend', 'index.html')

@app.route('/predict', methods=['POST'])
def predict_route():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    # Get uploaded file
    file = request.files['file']
    if not file.filename:
        return jsonify({'error': 'No file selected'}), 400

    # Fast-path rejection for non-image uploads. `mimetype` is
    # client-supplied, so the Pillow check below is the real guard.
    allowed_types = {'image/png', 'image/jpeg', 'image/jpg', 'image/webp', 'image/bmp'}
    if file.mimetype not in allowed_types:
        return jsonify({'error': 'Uploaded file must be an image (PNG, JPEG, WebP or BMP)'}), 400

    try:
        img = Image.open(file.stream).convert('RGB')
    except OSError:
        return jsonify({'error': 'Uploaded file is not a valid image'}), 400

    # Predict label
    label = predict(model, device, img)

    return jsonify({'prediction': label})

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory('frontend', path)

if __name__ == "__main__":
    app.run(debug=True)
