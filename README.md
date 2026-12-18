# PlantGuard AI
## AI-Based Plant Disease Detection and Crop Health Support

PlantGuard AI is a computer-vision application built to support early plant-health assessment. Users can upload a leaf image, view the configured model's prediction, and access supporting tools for visual analysis, crop-care guidance, weather awareness, and scan record management.

The application is developed with Python and Streamlit, using TensorFlow/Keras for deep-learning inference and Google Gemini for the bilingual farmer assistant.

> **Disclaimer:** PlantGuard is an academic decision-support prototype. Its predictions and image-based estimates are not a confirmed agronomic diagnosis. Important disease and treatment decisions should be verified with a qualified agricultural expert or local KVK.

---

## Table of Contents
- [Project Overview](#project-overview)
- [Application Features](#application-features)
- [Technology Stack](#technology-stack)
- [System Workflow](#system-workflow)
- [System Architecture](#system-architecture)
- [Repository Structure](#repository-structure)
- [Installation and Setup](#installation-and-setup)
- [Model Requirements](#model-requirements)
- [Deployment](#deployment)
- [Limitations and Responsible Use](#limitations-and-responsible-use)
- [Contributing](#contributing)
- [Project Information](#project-information)

---

## Project Overview

Plant diseases can affect crop quality and productivity. PlantGuard explores how deep learning and computer vision can help users inspect leaf images and organize plant-health observations in one application.

The image-analysis pipeline can combine:
1. **Disease classification** to predict a class supported by the trained model.
2. **Confidence reporting** to show the classifier's confidence for its prediction.
3. **Image segmentation** to estimate the image area marked by the configured segmentation model.
4. **Grad-CAM explainability** to visualize image regions that influence a model prediction, when the integration is compatible with the trained architecture.
5. **Care guidance** to provide general next steps associated with supported prediction labels.

Additional modules support crop monitoring, weather information, and farmer queries.

---

## Application Features

| Module | Description |
|---|---|
| Image-based disease classification | Processes an uploaded leaf image with the configured TensorFlow/Keras classifier. |
| Prediction confidence | Displays the classifier's confidence score with the predicted class. |
| Affected-area segmentation | Uses an optional segmentation model to generate a mask and image-area estimate. |
| Grad-CAM visualization | Provides an optional model-explanation visualization; availability depends on model architecture compatibility. |
| Disease-care recommendations | Displays general prevention and care guidance for supported labels. |
| Gemini Farmer Assistant | Provides agriculture-focused responses in Hindi or English and can use the latest scan context. |
| Weather information | Retrieves current weather information for a searched city through Open-Meteo. |
| Weather-related alerts | Applies basic humidity, rainfall, and temperature thresholds to show general crop-care alerts. |
| Plant and scan records | Maintains plant registry entries and scan history in local JSON storage. |
| Treatment and recovery logs | Records treatment activities and follow-up observations. |
| Reminders and advisory requests | Saves reminders and local agricultural advisory requests. |
| Backup and restore | Exports and restores application records using JSON. |

---

## Technology Stack

| Area | Tools and Libraries |
|---|---|
| Programming language | Python |
| Web application | Streamlit |
| Deep learning | TensorFlow, Keras |
| Image processing | OpenCV, Pillow, NumPy |
| Data handling | Pandas, JSON |
| Generative AI assistant | Google Gemini API (google-genai) |
| Weather service | Open-Meteo |
| Configuration | python-dotenv |

---

## System Workflow

The following flow describes the intended image-analysis path in the application.

~~~mermaid
flowchart TD
    A([Start]) --> B[Open PlantGuard application]
    B --> C[Upload plant leaf image]
    C --> D[Image validation and preprocessing]
    D --> E[Load trained classification model]
    E --> F[Predict plant disease class]
    F --> G[Display prediction and confidence]
    G --> H{Optional analysis available?}
    H -->|Segmentation model available| I[Generate segmentation mask]
    H -->|Grad-CAM compatible| J[Generate Grad-CAM visualization]
    H -->|Not available| K[Skip optional visualization]
    I --> L[Display available visual results]
    J --> L
    K --> L
    G --> M[Generate general care recommendations]
    L --> N[Show analysis results]
    M --> N
    N --> O([End])
~~~

## System Architecture

~~~mermaid
flowchart LR
    U[User] --> UI[Streamlit Interface]
    UI --> P[Image Analysis Pipeline]
    P --> PRE[Image Preprocessing]
    PRE --> CL[Classifier]
    CL --> OUT[Prediction and Confidence]
    P --> SEG[Segmentation Module]
    P --> GC[Grad-CAM Module]
    OUT --> REC[Recommendation Module]
    UI --> GA[Gemini Farmer Assistant]
    UI --> WX[Weather and Alert Features]
    UI --> DB[JSON Storage]
    SEG --> UI
    GC --> UI
    REC --> UI
    GA --> UI
    WX --> UI
    DB --> UI
~~~

---

## Repository Structure

~~~text
PlantGaurd/
|
|-- app.py
|-- requirements.txt
|-- .env.example
|-- models/
|   |-- classifier.keras
|   |-- class_names.json
|   |-- segmenter.keras
|
|-- data/
|   |-- .gitkeep
|
|-- src/
|   |-- classifier.py
|   |-- segmenter.py
|   |-- gradcam.py
|   |-- pipeline.py
|   |-- recommendations.py
|   |-- gemini_assistant.py
|   |-- features.py
|   |-- storage.py
|   |-- ui.py
|
|-- README.md
~~~

---

## Installation and Setup

### 1. Clone the repository

~~~bash
git clone https://github.com/Aashusharma2005/PlantGaurd.git
cd PlantGaurd
~~~

### 2. Create a virtual environment

Python 3.11 is recommended for this project environment.

**Windows PowerShell**

~~~powershell
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
~~~

If environment activation is restricted, invoke the environment's Python executable directly.

### 3. Install dependencies

~~~bash
python -m pip install --upgrade pip
pip install -r requirements.txt
~~~

### 4. Configure Gemini API access

Create a `.env` file in the project root and add your key:

~~~env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.1-flash-lite
~~~

Create an API key through [Google AI Studio](https://aistudio.google.com/).

Do not commit `.env` or expose API keys in source code, screenshots, or public issue reports. For Streamlit Community Cloud, configure these values through the app's Secrets settings.

### 5. Start the application

~~~bash
streamlit run app.py
~~~

Open the local URL shown in the terminal (normally `http://localhost:8501`).

---

## Model Requirements

The repository includes model-related assets under `models/`.

| File | Purpose |
|---|---|
| `classifier.keras` | Trained image-classification model |
| `class_names.json` | Mapping between model outputs and class labels |
| `segmenter.keras` | Segmentation model used for optional affected-area analysis |

The model files must match the preprocessing, input dimensions, output format, and class ordering expected by the source code.

Grad-CAM depends on the trained classifier's layer structure. A compatible convolutional layer and model graph are required; therefore, Grad-CAM output should not be assumed to work with every model architecture.

No accuracy, F1-score, dataset size, or segmentation metric is stated here. Add evaluation results only after measuring them on a documented, independent test set.

---

## Deployment

### Streamlit Community Cloud

1. Push the repository to GitHub.
2. Open [Streamlit Community Cloud](https://share.streamlit.io/).
3. Connect GitHub and select the `PlantGaurd` repository.
4. Set the application entry point to `app.py`.
5. Add the Gemini configuration in **App settings → Secrets**:

~~~toml
GEMINI_API_KEY = "your_gemini_api_key"
GEMINI_MODEL = "gemini-3.1-flash-lite"
~~~

6. Deploy the application and review the deployment logs.

Ensure model assets are accessible to the deployed app. Large model files may require an external model-storage or download strategy. The current JSON storage is local to the application environment; it should not be treated as durable production storage across all hosting restarts or rebuilds.

---

## Limitations and Responsible Use

- A model prediction is not a confirmed diagnosis.
- Confidence scores indicate model confidence, not disease severity or probability of successful treatment.
- Segmentation output is an image-area estimate and is not a validated agronomic severity score.
- Grad-CAM is an explanatory visualization, not a segmentation mask or proof of causality.
- Weather alerts are based on simple thresholds and do not constitute disease forecasting.
- Farmer Assistant responses are informational and should be checked against local crop conditions and expert advice.
- Consult a qualified agricultural expert or KVK before making important treatment decisions.

---

## Contributing

Contributions and suggestions are welcome.

1. Fork the repository.
2. Create a branch for your change.
3. Implement and test the change.
4. Submit a pull request with a concise explanation.

---

## Project Information

**Project:** PlantGuard AI  
**Repository:** [Aashusharma2005/PlantGaurd](https://github.com/Aashusharma2005/PlantGaurd)  
**Application framework:** Streamlit

---

<p align="center">
  <strong>PlantGuard AI — Computer Vision for Plant Health Support</strong>
</p>
