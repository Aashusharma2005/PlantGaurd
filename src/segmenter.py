
from pathlib import Path

import numpy as np
import tensorflow as tf
from PIL import Image


# ==========================================
# PLANTGUARD - U-NET SEGMENTATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_ROOT / "models" / "segmenter.keras"

IMAGE_SIZE = 256
MASK_THRESHOLD = 0.5

_model = None


def load_segmenter():
    """Load the trained U-Net model once."""
    global _model

    if _model is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"Segmentation model not found: {MODEL_PATH}"
            )

        _model = tf.keras.models.load_model(
            MODEL_PATH,
            compile=False
        )

    return _model


def predict_disease_mask(rgb, threshold=MASK_THRESHOLD):
    """
    Predict a segmentation mask from an RGB image.

    Returns:
        mask: original-size boolean mask
        probability_mask: original-size probability map
        affected_area: estimated percentage
        threshold: mask threshold
        success: prediction status
        error: error message, if any
    """

    try:
        image = np.asarray(rgb)

        if image.ndim != 3 or image.shape[-1] != 3:
            raise ValueError("Input must be an RGB image.")

        original_height, original_width = image.shape[:2]

        if original_height == 0 or original_width == 0:
            raise ValueError("Empty input image.")

        model = load_segmenter()

        # Same preprocessing as the training notebook
        resized = tf.image.resize(
            image,
            (IMAGE_SIZE, IMAGE_SIZE)
        ).numpy()

        resized = resized.astype(np.float32) / 255.0

        batch = np.expand_dims(resized, axis=0)

        # U-Net prediction
        prediction = model.predict(
            batch,
            verbose=0
        )

        prediction = np.asarray(prediction)

        if prediction.ndim != 4:
            raise ValueError(
                f"Unexpected model output shape: {prediction.shape}"
            )

        probability = prediction[0]

        if probability.ndim == 3:
            if probability.shape[-1] != 1:
                raise ValueError(
                    "Expected a single-channel segmentation output."
                )
            probability = probability[..., 0]

        if probability.ndim != 2:
            raise ValueError(
                f"Invalid mask shape: {probability.shape}"
            )

        if not np.all(np.isfinite(probability)):
            raise ValueError("Model returned invalid mask values.")

        # Resize probability map to original image size
        probability_image = Image.fromarray(
            np.clip(probability * 255, 0, 255).astype(np.uint8)
        )

        probability_image = probability_image.resize(
            (original_width, original_height),
            Image.Resampling.BILINEAR
        )

        probability_mask = (
            np.asarray(probability_image).astype(np.float32) / 255.0
        )

        # Binary mask
        binary_mask = probability_mask >= threshold

        affected_area = float(
            np.mean(binary_mask) * 100.0
        )

        return {
            "success": True,
            "mask": binary_mask,
            "probability_mask": probability_mask,
            "affected_area": round(affected_area, 2),
            "threshold": float(threshold),
            "error": None
        }

    except Exception as e:
        print(f"[PlantGuard Segmentation Error] {e}")

        return {
            "success": False,
            "mask": None,
            "probability_mask": None,
            "affected_area": None,
            "threshold": float(threshold),
            "error": str(e)
        }


def estimate_affected_area(rgb):
    """Return estimated affected area percentage."""

    result = predict_disease_mask(rgb)

    if not result["success"]:
        return None

    return result["affected_area"]
