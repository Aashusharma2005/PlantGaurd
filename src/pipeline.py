
from datetime import datetime
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

from src.recommendations import recommendation_for
from src.classifier import predict
from src.segmenter import (
    estimate_affected_area,
    predict_disease_mask
)
from src.gradcam import make_gradcam


# ==================================================
# IMAGE LOADING
# ==================================================

def load_rgb_image(raw):
    """
    Load uploaded image bytes and convert to RGB.
    """

    try:
        image = Image.open(BytesIO(raw)).convert("RGB")
        return np.array(image)

    except Exception as e:
        raise ValueError(
            f"Unable to read image: {e}"
        )


# ==================================================
# IMAGE VALIDATION
# ==================================================

def validate_image(rgb):
    """
    Validate image dimensions and image data.
    """

    if rgb is None:
        raise ValueError("No image provided.")

    if not isinstance(rgb, np.ndarray):
        raise ValueError(
            "Image must be a NumPy array."
        )

    if rgb.ndim != 3 or rgb.shape[-1] != 3:
        raise ValueError(
            "Image must be an RGB image."
        )

    if rgb.shape[0] < 32 or rgb.shape[1] < 32:
        raise ValueError(
            "Image resolution is too small."
        )

    if not np.all(np.isfinite(rgb)):
        raise ValueError(
            "Image contains invalid pixel values."
        )

    return True


# ==================================================
# IMAGE INFORMATION
# ==================================================

def get_image_information(rgb):
    """
    Get basic information about uploaded image.
    """

    height, width = rgb.shape[:2]

    return {
        "width": int(width),
        "height": int(height),
        "channels": int(rgb.shape[2]),
        "image_size": f"{width} x {height}",
        "format": "RGB"
    }


# ==================================================
# PLANT IDENTIFICATION
# ==================================================

def get_plant_name(label):
    """
    Extract plant name from PlantVillage-style labels.

    Example:
        Tomato___Early_blight -> Tomato
        Potato___Late_blight -> Potato
        Apple___Black_rot -> Apple
    """

    if not label:
        return "Unavailable"

    label = str(label).strip()

    if label.lower() in (
        "prediction unavailable",
        "unknown",
        "none"
    ):
        return "Unavailable"

    if "___" in label:
        plant = label.split("___", 1)[0]

    else:
        plant = label.split("_", 1)[0]

    plant = plant.replace("_", " ").strip()

    if not plant:
        return "Unknown"

    return plant.title()


# ==================================================
# DISEASE NAME
# ==================================================

def get_disease_name(label):
    """
    Extract disease name from classifier label.
    """

    if not label:
        return "Unavailable"

    label = str(label).strip()

    if label.lower() in (
        "prediction unavailable",
        "unknown",
        "none"
    ):
        return "Unavailable"

    if "___" in label:
        disease = label.split("___", 1)[1]

    else:
        parts = label.split("_", 1)
        disease = parts[1] if len(parts) > 1 else label

    disease = disease.replace("_", " ").strip()

    if disease.lower() == "healthy":
        return "Healthy"

    return disease.title() if disease else "Unknown"


# ==================================================
# DISEASE CLASSIFICATION
# ==================================================

def classify_plant(rgb):
    """
    Run trained classifier.

    Returns:
        label
        confidence
        class_index
        top_predictions
        error
    """

    try:

        result = predict(rgb)

        if not isinstance(result, dict):
            raise ValueError(
                "Invalid classifier response."
            )

        label = result.get("label")

        if not label:
            raise ValueError(
                "Classifier returned an empty label."
            )

        confidence = result.get("confidence")

        if confidence is not None:

            confidence = float(confidence)

            if not np.isfinite(confidence):
                raise ValueError(
                    "Invalid confidence value."
                )

            if confidence < 0 or confidence > 1:
                raise ValueError(
                    "Confidence must be between 0 and 1."
                )

        result["confidence"] = confidence

        result.setdefault(
            "top_predictions",
            []
        )

        result.setdefault(
            "error",
            None
        )

        return result

    except Exception as e:

        return {
            "label": "Prediction unavailable",
            "confidence": None,
            "class_index": None,
            "top_predictions": [],
            "error": str(e)
        }


# ==================================================
# DISEASE SEGMENTATION
# ==================================================

def analyze_severity(rgb):
    """
    Estimate affected area using segmentation model.

    IMPORTANT:
    This is an experimental segmentation estimate.
    It is not a verified agronomic disease severity score.
    """

    try:

        segmentation = predict_disease_mask(rgb)

        if segmentation is not None:

            area = segmentation.get(
                "affected_area"
            )

            if area is not None:

                area = float(area)

                if not np.isfinite(area):
                    raise ValueError(
                        "Invalid segmentation area."
                    )

                if not 0 <= area <= 100:
                    raise ValueError(
                        "Affected area must be between 0 and 100."
                    )

                return {
                    "severity": round(area, 2),
                    "mask": segmentation.get("mask"),
                    "threshold": segmentation.get("threshold"),
                    "status": "Available"
                }

        # Compatibility fallback
        area = estimate_affected_area(rgb)

        if area is not None:

            area = float(area)

            if not np.isfinite(area):
                raise ValueError(
                    "Invalid affected-area estimate."
                )

            if not 0 <= area <= 100:
                raise ValueError(
                    "Affected area must be between 0 and 100."
                )

            return {
                "severity": round(area, 2),
                "mask": None,
                "threshold": None,
                "status": "Available"
            }

        return {
            "severity": None,
            "mask": None,
            "threshold": None,
            "status": "Segmentation model unavailable"
        }

    except Exception as e:

        return {
            "severity": None,
            "mask": None,
            "threshold": None,
            "status": f"Segmentation error: {str(e)}"
        }


def create_segmentation_overlay(rgb, mask):
    """Create a red overlay for the predicted binary segmentation mask."""
    if mask is None:
        return None

    image = np.asarray(rgb)
    if image.dtype != np.uint8:
        image = np.clip(image, 0, 255).astype(np.uint8)

    binary_mask = np.asarray(mask)

    # Accept HxW and HxWx1 masks from different segmentation model outputs.
    if binary_mask.ndim == 3 and binary_mask.shape[-1] == 1:
        binary_mask = binary_mask[..., 0]

    if binary_mask.ndim != 2:
        print("[PlantGuard Segmentation] Expected a 2-D mask.")
        return None

    if binary_mask.shape != image.shape[:2]:
        print("[PlantGuard Segmentation] Mask dimensions do not match image.")
        return None

    binary_mask = binary_mask.astype(bool)

    overlay = image.copy()
    red = np.zeros_like(image)
    red[:, :] = (255, 0, 0)

    overlay[binary_mask] = (
        0.45 * image[binary_mask] + 0.55 * red[binary_mask]
    ).astype(np.uint8)

    return overlay


# ==================================================
# EXPERIMENTAL SEVERITY INTERPRETATION
# ==================================================

def get_experimental_severity(area):
    """
    Display experimental affected-area bands.

    These bands are illustrative only.
    They are not validated disease severity categories.
    """

    if area is None:
        return "Unavailable"

    area = float(area)

    if area < 10:
        return "Low estimated area"

    elif area < 25:
        return "Moderate estimated area"

    else:
        return "High estimated area"


# ==================================================
# GRAD-CAM
# ==================================================

def generate_gradcam(rgb, class_index):
    """Generate a saliency visualization using the configured model helper.

    The src.gradcam helper returns a dictionary containing success,
    overlay, heatmap, and error. This function returns the overlay image
    for the existing UI.
    """
    if class_index is None:
        return None

    try:
        output = make_gradcam(rgb, class_index)

        if isinstance(output, dict):
            if not output.get("success"):
                print(
                    "[PlantGuard Grad-CAM Error] ",
                    output.get("error", "Visualization unavailable")
                )
                return None

            return output.get("overlay")

        # Backward compatibility if make_gradcam returns an image array.
        if isinstance(output, np.ndarray):
            return output

        return None

    except Exception as e:
        print(f"[PlantGuard Grad-CAM Error] {e}")
        return None


# ==================================================
# RECOMMENDATIONS
# ==================================================

def generate_recommendation(label):
    """
    Generate disease-specific general guidance.
    """

    if not label or label == "Prediction unavailable":

        return (
            "Disease prediction is unavailable. "
            "Please upload a clear leaf image and "
            "consult an agricultural expert."
        )

    try:

        return recommendation_for(label)

    except Exception as e:

        print(
            f"[PlantGuard Recommendation Error] {e}"
        )

        return (
            "Unable to generate a recommendation. "
            "Please consult an agricultural expert."
        )


# ==================================================
# CONFIDENCE INTERPRETATION
# ==================================================

def get_confidence_status(confidence):
    """
    Interpret classifier confidence.

    Confidence is NOT disease severity.
    """

    if confidence is None:

        return {
            "level": "Unavailable",
            "message": (
                "Prediction confidence is unavailable."
            )
        }

    confidence = float(confidence)

    if confidence < 0.60:

        return {
            "level": "Low",
            "message": (
                "Low-confidence prediction. "
                "Retake a clear image and seek expert confirmation."
            )
        }

    elif confidence < 0.80:

        return {
            "level": "Moderate",
            "message": (
                "Moderate-confidence prediction. "
                "Confirm the result before treatment."
            )
        }

    else:

        return {
            "level": "High",
            "message": (
                "High model confidence, but the prediction "
                "still requires agricultural confirmation."
            )
        }


# ==================================================
# COMPLETE PLANT ANALYSIS PIPELINE
# ==================================================

def analyze_image(raw):
    """
    Complete PlantGuard AI analysis pipeline.

    Features:
        1. Image loading
        2. Image validation
        3. Image information
        4. Plant identification
        5. Disease classification
        6. Confidence calculation
        7. Top predictions
        8. Segmentation
        9. Experimental affected-area estimate
        10. Grad-CAM
        11. Disease recommendations
        12. Analysis timestamp
        13. Error reporting
    """

    # Step 1: Load image
    image = load_rgb_image(raw)

    # Step 2: Validate image
    validate_image(image)

    # Step 3: Image information
    image_info = get_image_information(image)

    # Step 4: Disease classification
    result = classify_plant(image)

    label = result.get(
        "label",
        "Prediction unavailable"
    )

    confidence = result.get("confidence")

    class_index = result.get("class_index")

    # Step 5: Plant identification
    plant_name = get_plant_name(label)

    # Step 6: Disease identification
    disease_name = get_disease_name(label)

    # Step 7: Confidence interpretation
    confidence_status = get_confidence_status(
        confidence
    )

    # Step 8: Segmentation
    severity_result = analyze_severity(image)

    area = severity_result.get("severity")

    # Step 9: Experimental area interpretation
    severity_level = get_experimental_severity(
        area
    )

    # Step 10: Grad-CAM
    gradcam = generate_gradcam(
        image,
        class_index
    )

    # Step 11: Build segmentation visualization
    segmentation_mask = severity_result.get("mask")
    segmentation_overlay = create_segmentation_overlay(
        image,
        segmentation_mask
    )

    # Step 12: Recommendations
    recommendation = generate_recommendation(
        label
    )

    # Step 13: Final result
    result.update({

        "timestamp": datetime.now().isoformat(
            timespec="seconds"
        ),

        "image_information": image_info,

        "plant_name": plant_name,

        "disease_name": disease_name,

        "severity": area,

        "severity_level": severity_level,

        # Keep the original key and provide aliases used by the UI.
        "segmentation_mask": segmentation_mask,
        "mask": segmentation_mask,
        "overlay": segmentation_overlay,
        "segmentation_overlay": segmentation_overlay,
        "original": image,

        "segmentation_threshold": severity_result.get(
            "threshold"
        ),

        "segmentation_status": severity_result.get(
            "status"
        ),

        "gradcam": gradcam,
        "gradcam_overlay": gradcam,

        "recommendation": recommendation,

        "confidence_status": confidence_status["level"],

        "message": confidence_status["message"],

        "analysis_status": (
            "Successful"
            if confidence is not None
            else "Prediction unavailable"
        ),

        "classifier_error": result.get("error"),

        "top_predictions": result.get(
            "top_predictions",
            []
        )
    })

    return result


# ==================================================
# SAVE ANALYSIS IMAGE
# ==================================================

def save_analysis_image(rgb, output_path):
    """
    Save original RGB image to a given path.
    """

    try:

        output_path = Path(output_path)

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        Image.fromarray(
            np.asarray(rgb).astype("uint8")
        ).save(output_path)

        return str(output_path)

    except Exception as e:

        print(
            f"[PlantGuard Image Save Error] {e}"
        )

        return None
