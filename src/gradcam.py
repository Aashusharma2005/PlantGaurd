
from pathlib import Path

import cv2
import numpy as np
import tensorflow as tf
from tensorflow import keras


# ==========================================
# MODEL CONFIGURATION
# ==========================================

ROOT = Path(__file__).resolve().parent.parent

MODEL_PATH = ROOT / "models" / "classifier.keras"

IMAGE_SIZE = (224, 224)

_model = None
_backbone = None
_grad_model = None
_head_model = None


# ==========================================
# LOAD CLASSIFIER
# ==========================================

def load_model():

    global _model

    if _model is None:

        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"Classifier not found: {MODEL_PATH}"
            )

        _model = keras.models.load_model(
            MODEL_PATH,
            compile=False
        )

    return _model


# ==========================================
# FIND EFFICIENTNET BACKBONE
# ==========================================

def find_backbone(model):

    for layer in model.layers:

        if isinstance(layer, keras.Model):

            if "efficientnet" in layer.name.lower():
                return layer

    raise ValueError(
        "EfficientNetV2B0 backbone not found."
    )


# ==========================================
# BUILD GRAD-CAM MODEL
# ==========================================

def build_gradcam_model():

    global _backbone
    global _grad_model
    global _head_model

    if _grad_model is not None:
        return

    model = load_model()

    _backbone = find_backbone(model)

    # Find the exact convolution layer used in Colab
    try:
        target_layer = _backbone.get_layer("top_conv")
    except ValueError:
        raise ValueError(
            "top_conv layer not found in EfficientNet."
        )

    # Extract convolution features and backbone output
    _grad_model = keras.Model(
        inputs=_backbone.input,
        outputs=[
            target_layer.output,
            _backbone.output
        ]
    )

    # Find classifier head after EfficientNet
    backbone_index = model.layers.index(_backbone)

    head_layers = model.layers[backbone_index + 1:]

    if not head_layers:
        raise ValueError(
            "Classification head not found."
        )

    # Build classification head separately
    feature_input = keras.Input(
        shape=_backbone.output.shape[1:]
    )

    x = feature_input

    for layer in head_layers:

        try:
            x = layer(x, training=False)
        except TypeError:
            x = layer(x)

    _head_model = keras.Model(
        feature_input,
        x
    )


# ==========================================
# GENERATE GRAD-CAM
# ==========================================

def make_gradcam(rgb, class_index=None):

    try:

        build_gradcam_model()

        image = np.asarray(rgb)

        if image.ndim != 3 or image.shape[-1] != 3:
            raise ValueError(
                "Input must be an RGB image."
            )

        image = np.clip(
            image, 0, 255
        ).astype(np.uint8)

        original_h, original_w = image.shape[:2]

        # Resize image
        resized = cv2.resize(
            image,
            IMAGE_SIZE
        )

        # EfficientNetV2 was trained with
        # include_preprocessing=True.
        # Therefore retain 0-255 pixel values.
        input_tensor = tf.convert_to_tensor(
            resized.astype(np.float32)[None, ...]
        )

        # Calculate feature maps and predictions
        with tf.GradientTape() as tape:

            conv_features, backbone_features = _grad_model(
                input_tensor,
                training=False
            )

            tape.watch(conv_features)

            predictions = _head_model(
                backbone_features,
                training=False
            )

            if class_index is None:

                class_index = int(
                    tf.argmax(
                        predictions[0]
                    ).numpy()
                )

            class_index = int(class_index)

            if not 0 <= class_index < int(predictions.shape[-1]):
                raise ValueError(
                    "Invalid class index."
                )

            class_score = predictions[:, class_index]

        # Calculate gradients
        gradients = tape.gradient(
            class_score,
            conv_features
        )

        if gradients is None:
            raise ValueError(
                "Gradients could not be calculated."
            )

        # Global average pooling
        weights = tf.reduce_mean(
            gradients,
            axis=(1, 2)
        )

        # Weighted combination of feature maps
        cam = tf.reduce_sum(
            conv_features * weights[:, None, None, :],
            axis=-1
        )

        # ReLU activation
        cam = tf.nn.relu(cam)[0].numpy()

        # Normalize heatmap
        maximum = np.max(cam)

        if maximum <= 0:
            raise ValueError(
                "Grad-CAM heatmap is empty."
            )

        cam = cam / maximum

        # Resize to original image dimensions
        cam = cv2.resize(
            cam,
            (original_w, original_h)
        )

        # Convert to heatmap
        heatmap = np.uint8(
            np.clip(cam, 0, 1) * 255
        )

        heatmap = cv2.applyColorMap(
            heatmap,
            cv2.COLORMAP_JET
        )

        heatmap = cv2.cvtColor(
            heatmap,
            cv2.COLOR_BGR2RGB
        )

        # Create overlay
        overlay = cv2.addWeighted(
            image,
            0.55,
            heatmap,
            0.45,
            0
        )

        return {
            "success": True,
            "heatmap": heatmap,
            "overlay": overlay,
            "class_index": class_index,
            "error": None
        }

    except Exception as e:

        return {
            "success": False,
            "heatmap": None,
            "overlay": None,
            "class_index": None,
            "error": str(e)
        }


# ==========================================
# TEST GRAD-CAM
# ==========================================

def test_gradcam(rgb):

    result = make_gradcam(rgb)

    if not result["success"]:
        print("Grad-CAM Error:", result["error"])
        return None

    print("Grad-CAM generated successfully!")

    return result
