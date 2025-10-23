from flask import Flask, render_template, request
import tensorflow as tf
from tensorflow.keras.preprocessing import image
from tensorflow.keras.models import Model
import numpy as np
import cv2
import os
import uuid
from werkzeug.utils import secure_filename

# --- Flask setup ---
app = Flask(__name__)
UPLOAD_FOLDER = 'static/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# --- Load trained model ---
MODEL_PATH = "model/brain_tumor_model.h5"

try:
    model = tf.keras.models.load_model(MODEL_PATH)
    print("✅ Model loaded successfully.")
except Exception as e:
    raise RuntimeError(f"❌ Failed to load model at '{MODEL_PATH}': {e}")

# Get class names from model (assuming softmax layer)
class_names = list(getattr(model, 'classes', []))  # optional if you've saved class names
if not class_names:
    class_names = ['Glioma', 'Meningioma', 'No Tumor', 'Pituitary']  # <-- Adjust to your actual classes
    print("⚠️ Using default class names:", class_names)

# --- Heatmap Generator ---
def generate_heatmap(img_path):
    try:
        IMG_SIZE = (224, 224)  # Match training size

        # Load and preprocess image
        img = image.load_img(img_path, target_size=IMG_SIZE)
        img_array = image.img_to_array(img)
        img_array = img_array / 255.0
        x = np.expand_dims(img_array, axis=0)

        # Prediction
        preds = model.predict(x)[0]  # Get softmax probabilities
        pred_index = np.argmax(preds)
        confidence = preds[pred_index]
        pred_class_name = class_names[pred_index] if pred_index < len(class_names) else f"Class {pred_index}"

        print(f"✅ Prediction: {pred_class_name} ({confidence:.2%})")

        # Grad-CAM setup
        last_conv = None
        for layer in reversed(model.layers):
            if isinstance(layer, tf.keras.layers.Conv2D):
                last_conv = layer.name
                break

        if last_conv is None:
            raise ValueError("❌ No Conv2D layer found in the model for Grad-CAM.")

        grad_model = Model(inputs=model.input,
                           outputs=[model.get_layer(last_conv).output, model.output])

        with tf.GradientTape() as tape:
            conv_outputs, predictions = grad_model(x)
            loss = predictions[:, pred_index]

        grads = tape.gradient(loss, conv_outputs)
        pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))
        conv_outputs = conv_outputs[0]
        heatmap = tf.reduce_sum(conv_outputs * pooled_grads, axis=-1)
        heatmap = np.maximum(heatmap, 0) / (tf.reduce_max(heatmap) + 1e-8)
        heatmap = heatmap.numpy()

        # Prepare overlay image
        heatmap = cv2.resize(heatmap, IMG_SIZE)
        heatmap = np.uint8(255 * heatmap)
        heatmap_color = cv2.applyColorMap(heatmap, cv2.COLORMAP_JET)

        orig = cv2.imread(img_path)
        orig = cv2.resize(orig, IMG_SIZE)
        overlay = cv2.addWeighted(orig, 0.6, heatmap_color, 0.4, 0)

        # Save heatmap image
        heatmap_filename = f"heat_{uuid.uuid4().hex}.jpg"
        heatmap_path = os.path.join(UPLOAD_FOLDER, heatmap_filename)
        cv2.imwrite(heatmap_path, overlay)

        result_text = f"✅ {pred_class_name} Detected<br>Confidence: {confidence:.2%}"
        return result_text, heatmap_filename

    except Exception as e:
        print(f"❌ Error generating heatmap: {e}")
        return "❌ Error generating prediction.", None

# --- Routes ---
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/predict", methods=["POST"])
def predict():
    if 'file' not in request.files:
        return render_template("index.html", prediction="❌ No file uploaded.", img=None)

    file = request.files['file']
    if file.filename == "":
        return render_template("index.html", prediction="❌ No file selected.", img=None)

    try:
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        prediction, heatmap_img = generate_heatmap(filepath)
        return render_template("index.html", prediction=prediction, img=heatmap_img)

    except Exception as e:
        print(f"❌ Error during prediction: {e}")
        return render_template("index.html", prediction="❌ Error during prediction.", img=None)

# --- Run App ---
if __name__ == "__main__":
    app.run(debug=True)
