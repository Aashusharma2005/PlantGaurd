# PlantGuard AI
### AI-Based Plant Disease Detection, Visual Analysis & Crop Health Support

<p align="left">
  <img src="https://img.shields.io/badge/Python-3.11-blue?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/TensorFlow-2.16.1-FF6F00?logo=tensorflow&logoColor=white" alt="TensorFlow">
  <img src="https://img.shields.io/badge/Keras-3.x-D00000?logo=keras&logoColor=white" alt="Keras">
  <img src="https://img.shields.io/badge/License-Academic%20Project-lightgrey" alt="Project">
</p>

PlantGuard AI is a computer-vision application developed to support preliminary plant-health screening. It allows users to register plants, upload leaf images, view deep-learning predictions, inspect visual analysis outputs, and access crop-care support tools through a single Streamlit interface.

The application combines a TensorFlow/Keras image-analysis pipeline with optional segmentation and Grad-CAM visualizations, a bilingual Gemini-powered farmer assistant, weather information, crop-risk screening alerts, recovery tracking, and JSON-based record backup.

> **Responsible-use notice:** PlantGuard is an academic decision-support prototype. Its predictions and image-based estimates are not a confirmed diagnosis. Always verify important disease and treatment decisions with a qualified agricultural expert or local Krishi Vigyan Kendra (KVK).

---

## Contents

- [Application Preview](#application-preview)
- [Project Objectives](#project-objectives)
- [Core Features](#core-features)
- [Technology Stack](#technology-stack)
- [Image Analysis Workflow](#image-analysis-workflow)
- [System Architecture](#system-architecture)
- [Repository Structure](#repository-structure)
- [Local Installation](#local-installation)
- [Model Assets](#model-assets)
- [Streamlit Deployment](#streamlit-deployment)
- [Limitations](#limitations)
- [Contributing](#contributing)
- [Project Team](#project-team)

---

## Application Preview

The following gallery is designed for screenshots captured from the actual PlantGuard application.

> **Screenshot files must exist in the repository at the paths below for GitHub to render them.** The screenshots below are stored in the repository root alongside `README.md`.

### Dashboard and plant management

| Application overview | Plant registry |
|---|---|
| ![PlantGuard overview](overview.jpg) | ![Plant registry](plant-registry.jpg) |

### Disease screening and visual explainability

| Uploaded leaf and image quality | Disease prediction |
|---|---|
| ![Image quality report](image-quality.jpg) | ![Disease prediction](prediction.jpg) |

| Segmentation overlay | Grad-CAM visualization |
|---|---|
| ![Segmentation overlay](segmentation.jpg) | ![Grad-CAM heatmap](gradcam.jpg) |

### Crop support and monitoring

| Farmer Assistant | Recovery Tracker |
|---|---|
| ![Farmer Assistant](farmer-assistant.jpg) | ![Recovery Tracker](recovery-tracker.jpg) |

| Weather and crop alerts | Backup and restore |
|---|---|
| ![Weather alerts](weather-alerts.jpg) | ![Backup and restore](backup-restore.jpg) |

---

## Project Objectives

- Explore the use of deep learning for image-based plant disease classification.
- Provide visual aids that help users inspect model outputs.
- Estimate affected image regions through an optional segmentation model.
- Make crop-care information more accessible through a bilingual assistant.
- Help users organize plant records, scans, and recovery observations.
- Present basic weather information and threshold-based crop-care alerts.

---

## Core Features

| Feature | Description |
|---|---|
| Plant registry | Register plants with a nickname, crop type, location, and planting date. |
| Leaf image screening | Upload a leaf image and process it through the configured classifier. |
| Disease classification | Display the predicted class returned by the trained model. |
| Prediction confidence | Display the classifier's confidence score. It should not be interpreted as disease severity. |
| Image quality report | Show image dimensions and basic quality indicators such as brightness and contrast. |
| Affected-area segmentation | Generate a segmentation mask and an experimental image-area estimate when a compatible segmentation model is available. |
| Grad-CAM | Generate a heatmap to help visualize image regions influencing the classifier, when supported by the model architecture. |
| Care and prevention guidance | Display general information associated with supported prediction labels. |
| Bilingual Farmer Assistant | Ask agriculture-related questions in Hindi or English using the Gemini integration. |
| Weather information | Retrieve current weather information for a searched city using Open-Meteo. |
| Crop-risk screening alerts | Show general alerts based on selected weather thresholds. These are not disease forecasts. |
| Recovery Tracker | Record follow-up photos and compare experimental image-area estimates over time. |
| Treatment and reminders | Maintain treatment logs, reminders, and advisory-related records. |
| Backup and restore | Export and restore application records in JSON format. |

---

## Technology Stack

### Programming languages and data formats

| Technology | Role in the project |
|---|---|
| Python | Main application, model inference, data processing, and backend logic. |
| JavaScript | Small browser-side speech interaction embedded in the Streamlit interface. |
| HTML | Custom interface elements rendered through Streamlit HTML components. |
| CSS | Styling for selected custom interface elements. |
| JSON | Class labels, application records, and backup data formats. |

### Frameworks and Python libraries

| Technology | Role |
|---|---|
| Streamlit | Interactive web application and user interface. |
| TensorFlow | Deep-learning model execution. |
| Keras | Loading and running trained `.keras` models. |
| NumPy | Array operations and numerical processing. |
| Pandas | Data handling and tabular operations. |
| OpenCV | Image processing utilities. |
| Pillow | Image loading, conversion, and manipulation. |
| Matplotlib | Visualization support. |
| Scikit-learn | Machine-learning utilities available in the project environment. |
| Requests | HTTP requests to external services. |
| python-dotenv | Local environment-variable loading. |

### AI services and external data

| Service / Method | Purpose |
|---|---|
| Google Gemini API (`google-genai`) | Bilingual agriculture-focused assistant. |
| Open-Meteo Geocoding API | Resolve a searched city to coordinates. |
| Open-Meteo Forecast API | Retrieve current weather observations. |
| Grad-CAM | Explainability visualization for compatible classifier architectures. |
| Computer vision segmentation | Produce an image mask using the configured segmentation model. |

### Development and deployment

- Visual Studio Code
- Git and GitHub
- Google Colab (model training / experimentation workflow)
- Streamlit Community Cloud
- Python virtual environments

---

## Image Analysis Workflow

The workflow below describes the image-screening process and optional visual-analysis branches.

~~~mermaid
flowchart TD
    A([Start]) --> B[Open PlantGuard]
    B --> C[Select or register a plant]
    C --> D[Upload leaf image]
    D --> E[Validate image and assess quality]
    E --> F[Preprocess image]
    F --> G[Load trained classifier]
    G --> H[Predict supported disease class]
    H --> I[Display class and confidence]
    I --> J{Optional model available?}
    J -->|Segmentation| K[Generate affected-area mask]
    J -->|Compatible Grad-CAM| L[Generate explanation heatmap]
    J -->|Unavailable| M[Skip unavailable visualization]
    K --> N[Display available visual outputs]
    L --> N
    M --> N
    I --> O[Retrieve general care guidance]
    N --> P[Present screening results]
    O --> P
    P --> Q[Save scan and follow-up record]
    Q --> R([End])
~~~

## System Architecture

~~~mermaid
flowchart LR
    USER[User] --> APP[Streamlit Application]
    APP --> REG[Plant Registry and Scan UI]
    APP --> PIPE[Image Analysis Pipeline]
    PIPE --> PRE[Image Preprocessing]
    PRE --> CLS[TensorFlow / Keras Classifier]
    CLS --> PRED[Class and Confidence]
    PIPE --> SEG[Segmentation Module]
    PIPE --> CAM[Grad-CAM Module]
    PRED --> CARE[Care Recommendations]
    APP --> GEM[Gemini Farmer Assistant]
    APP --> WX[Open-Meteo Weather Service]
    APP --> ALERT[Weather Threshold Alerts]
    APP --> STORE[JSON Storage]
    STORE --> BACKUP[Backup and Restore]
    PRED --> RESULT[Results Interface]
    SEG --> RESULT
    CAM --> RESULT
    CARE --> RESULT
~~~

---

## Repository Structure

~~~text
PlantGaurd/
|
|-- app.py
|-- requirements.txt
|-- .env.example
|-- README.md
|
|-- models/
|   |-- classifier.keras
|   |-- class_names.json
|   |-- segmenter.keras
|
|-- data/
|   |-- plantguard_data.json       # Created locally at runtime
|   |-- treatment_photos/          # Runtime photos
|
|-- overview.jpg                  # Application dashboard screenshot
|-- plant-registry.jpg             # Plant registry screenshot
|-- image-quality.jpg              # Image quality screenshot
|-- prediction.jpg                 # Disease prediction screenshot
|-- segmentation.jpg               # Segmentation result screenshot
|-- gradcam.jpg                    # Grad-CAM visualization screenshot
|-- farmer-assistant.jpg           # Farmer Assistant screenshot
|-- recovery-tracker.jpg           # Recovery Tracker screenshot
|-- weather-alerts.jpg             # Weather alerts screenshot
|-- backup-restore.jpg             # Backup and restore screenshot
|
|-- src/
    |-- classifier.py
    |-- segmenter.py
    |-- gradcam.py
    |-- pipeline.py
    |-- recommendations.py
    |-- gemini_assistant.py
    |-- features.py
    |-- storage.py
    |-- ui.py
~~~

---

## Local Installation

### Prerequisites

- Python 3.11 recommended
- Git
- The trained model assets required by the application
- A Gemini API key for the AI Farmer Assistant

### 1. Clone the repository

~~~bash
git clone https://github.com/Aashusharma2005/PlantGaurd.git
cd PlantGaurd
~~~

### 2. Create and activate a virtual environment

**Windows PowerShell**

~~~powershell
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
~~~

### 3. Install dependencies

~~~bash
python -m pip install --upgrade pip
pip install -r requirements.txt
~~~

### 4. Configure environment variables

Create a `.env` file in the project root:

~~~env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.1-flash-lite
~~~

Generate an API key through [Google AI Studio](https://aistudio.google.com/).

**Security:** Never commit the `.env` file or expose API keys in source code, screenshots, or public logs.

### 5. Add model files

Place the model files in the `models/` directory. See [Model Assets](#model-assets).

### 6. Run the application

~~~bash
streamlit run app.py
~~~

Open the local address printed by Streamlit, usually `http://localhost:8501`.

---

## Model Assets

| File | Requirement | Description |
|---|---|---|
| `classifier.keras` | Required for disease screening | Trained image-classification model. |
| `class_names.json` | Required for label mapping | Class names in the same order as the classifier output. |
| `segmenter.keras` | Optional for segmentation | Trained model used to generate the affected-area mask. |

The model assets must match the input preprocessing, image dimensions, output format, and class ordering expected by the source code.

Grad-CAM depends on the internal layer structure of the classifier. The visualization is available only when the model architecture exposes a compatible convolutional feature layer.

No model accuracy or benchmark metric is claimed in this README. Add evaluation metrics only after testing on a documented, independent dataset.

---

## Streamlit Deployment

1. Push the repository to GitHub.
2. Open [Streamlit Community Cloud](https://share.streamlit.io/).
3. Connect your GitHub account.
4. Select the `PlantGaurd` repository and the correct branch.
5. Set the main file path to `app.py`.
6. Add secrets under the app's **Settings → Secrets** section:

~~~toml
GEMINI_API_KEY = "your_gemini_api_key"
GEMINI_MODEL = "gemini-3.1-flash-lite"
~~~

7. Deploy and review the application logs.

Ensure the model files are available to the deployed application. Large model files may require external storage or a download step. The current JSON-based storage is local to the runtime and should not be treated as persistent production storage across rebuilds or restarts.

**Live application:** [plantguard.streamlit.app](https://plantguard.streamlit.app/)

---

## Limitations and Responsible Use

- A prediction is a model output, not a confirmed plant disease diagnosis.
- Confidence is not the same as probability of successful treatment or disease severity.
- The segmentation percentage is an experimental image-area estimate, not a validated agronomic severity score.
- Grad-CAM highlights influential image regions; it is not a disease mask or proof of causality.
- Weather alerts use simple thresholds and do not constitute disease prediction.
- Gemini responses may be incomplete or inaccurate and should be checked against local conditions.
- Consult a qualified agricultural expert or KVK before applying pesticides, fungicides, or other treatments.

---

## Contributing

Contributions, issue reports, and suggestions are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Make a focused change.
4. Test the change locally.
5. Open a pull request with a clear description.

---

## Project Team

PlantGuard AI is an academic project developed collaboratively. Add or update contributor names and GitHub profile links here when the team has confirmed the preferred public details.

---

## Project Links

- **GitHub Repository:** [Aashusharma2005/PlantGaurd](https://github.com/Aashusharma2005/PlantGaurd)
- **Live Application:** [plantguard.streamlit.app](https://plantguard.streamlit.app/)

<p align="center">
  <strong>PlantGuard AI | Deep Learning • Computer Vision • Agriculture</strong>
</p>
