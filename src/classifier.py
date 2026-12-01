from pathlib import Path
import json

import cv2
import numpy as np
import tensorflow as tf
from tensorflow import keras


PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_ROOT / "models" / "classifier.keras"
CLASS_NAMES_PATH = PROJECT_ROOT / "models" / "class_names.json"

IMAGE_SIZE = (224, 224)
TOP_K = 5

_model = None
_class_names = None


def load_model():
    """Load the trained classifier once."""
    global _model

    if _model is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(f"Classifier model not found: {MODEL_PATH}")

        _model = keras.models.load_model(MODEL_PATH, compile=False)

    return _model


def load_class_names():
    """Load labels in the exact order used during training."""
    global _class_names

    if _class_names is None:
        if not CLASS_NAMES_PATH.exists():
            raise FileNotFoundError(f"Class names file not found: {CLASS_NAMES_PATH}")

        with open(CLASS_NAMES_PATH, "r", encoding="utf-8") as file:
            names = json.load(file)

        if not isinstance(names, list) or not names:
            raise ValueError("class_names.json must contain a non-empty JSON list.")

        if not all(isinstance(name, str) for name in names):
            raise ValueError("Every class name must be a string.")

        _class_names = names

    return _class_names


def preprocess_image(rgb):
    """
    Prepare RGB input for EfficientNetV2B0.
    Training used include_preprocessing=True, so keep pixels in 0-255.
    Do NOT divide by 255 here.
    """
    image = np.asarray(rgb)

    if image.ndim != 3 or image.shape[-1] != 3:
        raise ValueError("Expected an RGB image with shape (height, width, 3).")

    if image.size == 0:
        raise ValueError("The uploaded image is empty.")

    if not np.all(np.isfinite(image)):
        raise ValueError("Image contains invalid pixel values.")

    if image.dtype != np.uint8:
        image = np.clip(image, 0, 255).astype(np.uint8)

    resized = cv2.resize(image, IMAGE_SIZE, interpolation=cv2.INTER_AREA)
    batch = resized.astype(np.float32)[None, ...]
    return tf.convert_to_tensor(batch, dtype=tf.float32)


def predict(rgb):
    """
    Predict a plant disease from an RGB image.

    Return keys expected by src.pipeline:
    label, confidence, class_index, top_predictions, error.
    """
    try:
        model = load_model()
        class_names = load_class_names()
        input_tensor = preprocess_image(rgb)

        output = model(input_tensor, training=False)

        if isinstance(output, (list, tuple)):
            if not output:
                raise ValueError("Classifier returned an empty output.")
            output = output[0]

        if isinstance(output, dict):
            if len(output) != 1:
                raise ValueError("Classifier returned multiple named outputs.")
            output = next(iter(output.values()))

        scores = np.asarray(output, dtype=np.float32)

        if scores.ndim == 2:
            if scores.shape[0] != 1:
                raise ValueError(f"Expected one prediction, got shape {scores.shape}.")
            scores = scores[0]
        elif scores.ndim != 1:
            raise ValueError(f"Unexpected classifier output shape: {scores.shape}")

        if scores.size != len(class_names):
            raise ValueError(
                f"Model returned {scores.size} scores, but class_names.json "
                f"contains {len(class_names)} labels."
            )

        if not np.all(np.isfinite(scores)):
            raise ValueError("Classifier returned invalid prediction scores.")

        # The trained model uses a softmax output. Apply softmax only if
        # the returned values do not already form a probability distribution.
        is_probability = (
            np.all(scores >= 0.0)
            and np.all(scores <= 1.0)
            and np.isclose(float(np.sum(scores)), 1.0, atol=1e-3)
        )
        probabilities = scores if is_probability else tf.nn.softmax(scores).numpy()

        class_index = int(np.argmax(probabilities))
        confidence = float(probabilities[class_index])

        top_indices = np.argsort(probabilities)[::-1][:min(TOP_K, len(class_names))]
        top_predictions = [
            {
                "label": class_names[int(index)],
                "confidence": float(probabilities[int(index)]),
                "class_index": int(index)
            }
            for index in top_indices
        ]

        return {
            "label": class_names[class_index],
            "confidence": confidence,
            "class_index": class_index,
            "top_predictions": top_predictions,
            "error": None
        }

    except Exception as error:
        return {
            "label": "Prediction unavailable",
            "confidence": None,
            "class_index": None,
            "top_predictions": [],
            "error": str(error)
        }


def get_classifier_status():
    """Check whether model output count matches the class-name list."""
    try:
        model = load_model()
        class_names = load_class_names()
        output_shape = model.output_shape

        if isinstance(output_shape, list):
            output_shape = output_shape[0]

        output_count = int(output_shape[-1])

        if output_count != len(class_names):
            return {
                "available": False,
                "message": (
                    f"Model has {output_count} outputs but "
                    f"{len(class_names)} class names were found."
                )
            }

        return {
            "available": True,
            "message": "Classifier and class names loaded successfully.",
            "classes": len(class_names),
            "input_size": IMAGE_SIZE
        }

    except Exception as error:
        return {"available": False, "message": str(error)}
