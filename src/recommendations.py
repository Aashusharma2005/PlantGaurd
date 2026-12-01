
# ==========================================
# PLANTGUARD DISEASE RECOMMENDATIONS
# ==========================================

RECOMMENDATIONS = {

    "healthy": {
        "status": "Healthy",
        "message": (
            "No disease detected among the model's supported classes. "
            "Continue regular plant monitoring."
        ),
        "actions": [
            "Inspect leaves regularly.",
            "Maintain balanced irrigation.",
            "Remove weeds around the plant.",
            "Use clean gardening tools.",
            "Monitor new leaves for unusual symptoms."
        ]
    },

    "early blight": {
        "status": "Possible Early Blight",
        "message": (
            "The image may show symptoms associated with early blight. "
            "Confirm the diagnosis before treatment."
        ),
        "actions": [
            "Remove severely affected leaves where appropriate.",
            "Avoid overhead irrigation.",
            "Provide sufficient spacing and airflow.",
            "Avoid working with wet foliage.",
            "Ask a local agricultural expert about crop-specific treatment."
        ]
    },

    "late blight": {
        "status": "Possible Late Blight",
        "message": (
            "The image may show symptoms associated with late blight. "
            "Prompt expert confirmation is important."
        ),
        "actions": [
            "Inspect nearby plants for similar symptoms.",
            "Avoid overhead watering.",
            "Do not move potentially infected plant material between fields.",
            "Remove affected material safely according to local guidance.",
            "Seek prompt crop-specific advice from an agricultural expert."
        ]
    },

    "powdery mildew": {
        "status": "Possible Powdery Mildew",
        "message": (
            "The image may show symptoms associated with powdery mildew."
        ),
        "actions": [
            "Improve airflow around plants.",
            "Avoid excessive nitrogen fertilization.",
            "Inspect both sides of leaves.",
            "Remove heavily affected material where appropriate.",
            "Confirm the diagnosis before applying treatment."
        ]
    },

    "rust": {
        "status": "Possible Rust Disease",
        "message": (
            "The image may show symptoms associated with rust disease."
        ),
        "actions": [
            "Inspect nearby leaves and plants.",
            "Avoid handling wet foliage.",
            "Remove affected plant material where appropriate.",
            "Maintain good spacing and airflow.",
            "Consult a local agricultural expert for treatment guidance."
        ]
    },

    "leaf mold": {
        "status": "Possible Leaf Mold",
        "message": (
            "The image may show symptoms associated with leaf mold."
        ),
        "actions": [
            "Improve ventilation around plants.",
            "Avoid unnecessary leaf wetness.",
            "Inspect the underside of leaves.",
            "Remove severely affected leaves where appropriate.",
            "Confirm the diagnosis before treatment."
        ]
    },

    "bacterial spot": {
        "status": "Possible Bacterial Spot",
        "message": (
            "The image may show symptoms associated with bacterial spot."
        ),
        "actions": [
            "Avoid handling plants when foliage is wet.",
            "Clean tools after working with affected plants.",
            "Avoid splashing water between plants.",
            "Inspect nearby plants for spreading symptoms.",
            "Seek expert confirmation before treatment."
        ]
    }
}


# ==========================================
# GET RECOMMENDATION
# ==========================================

def recommendation_for(label):

    name = str(label or "").lower().strip()

    # Healthy plant
    if "healthy" in name:

        return RECOMMENDATIONS["healthy"]["message"]

    # Match known disease
    for disease, data in RECOMMENDATIONS.items():

        if disease != "healthy" and disease in name:

            return data["message"]

    # Unknown disease
    return (
        "The model prediction does not have a specific "
        "recommendation available. Inspect the plant carefully "
        "and confirm the disease with a local agricultural expert "
        "before applying any treatment."
    )


# ==========================================
# GET DETAILED ACTIONS
# ==========================================

def get_recommendation_details(label):

    name = str(label or "").lower().strip()

    if "healthy" in name:

        return RECOMMENDATIONS["healthy"]

    for disease, data in RECOMMENDATIONS.items():

        if disease != "healthy" and disease in name:

            return data

    return {
        "status": "Expert Confirmation Required",
        "message": (
            "No disease-specific guidance is available "
            "for this prediction."
        ),
        "actions": [
            "Take a clear photograph of the affected leaf.",
            "Inspect other leaves and nearby plants.",
            "Record when the symptoms first appeared.",
            "Consult a local agricultural expert."
        ]
    }
