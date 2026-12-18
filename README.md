# 🌿 PlantGuard AI
### AI-Powered Plant Disease Detection & Crop Care Assistant

PlantGuard AI is a Streamlit-based plant health support application designed to help users inspect plant leaf images, understand possible disease symptoms, and keep track of crop-care activities. It combines a machine-learning inference pipeline with visual analysis hooks, practical recommendations, weather information, and a bilingual AI farmer assistant.

> **Note:** PlantGuard is a decision-support prototype, not a substitute for diagnosis by an agricultural expert. Model predictions and affected-area estimates should be independently validated before being used for treatment decisions.

---

## ✨ Key Features

| Feature | What it does |
|---|---|
| 🌱 Plant disease classification | Analyzes an uploaded leaf image using the configured classification model. |
| 🔎 Prediction confidence | Displays the model's confidence alongside the predicted class. Confidence is not the same as disease severity. |
| 🧩 Affected-area analysis | Supports an optional segmentation model to estimate the portion of the image marked as affected. |
| 🔥 Grad-CAM explainability hook | Includes an optional Grad-CAM integration for visualizing image regions influencing a prediction. Compatibility depends on the trained model architecture. |
| 💡 Disease-care recommendations | Provides general care and prevention guidance for supported prediction labels. |
| 🤖 Gemini Farmer Assistant | Answers agriculture-related questions in simple Hindi or English and can use the latest scan as context. |
| 🌦️ Weather information | Retrieves current weather details for a searched city using Open-Meteo services. |
| ⚠️ Weather-related crop alerts | Shows basic humidity, rainfall, and temperature screening alerts. These are general alerts, not disease forecasts. |
| 🪴 Plant registry & scan history | Stores plant records and previous scan information. |
| 📝 Treatment & recovery logs | Helps record treatment activities and follow-up observations. |
| 🔔 Reminders & advisory requests | Saves follow-up reminders and local agricultural advisory requests. |
| 💾 Data backup & restore | Supports JSON backup and restoration of application records. |

---

## 🧰 Tech Stack

- **Language:** Python
- **Web application:** Streamlit
- **Deep learning:** TensorFlow, Keras
- **Image processing:** OpenCV, Pillow, NumPy
- **Data handling:** Pandas, JSON
- **AI assistant:** Google Gemini API (google-genai)
- **Weather data:** Open-Meteo
- **Configuration:** python-dotenv

---

## 🏗️ Project Structure

~~~text
PlantGaurd/
│
├── app.py                    # Main Streamlit application
├── requirements.txt           # Python dependencies
├── .env.example              # Example environment variables
│
├── models/
│   ├── classifier.keras      # Required: trained classification model
│   ├── class_names.json      # Required: class-label mapping
│   └── segmenter.keras       # Optional: segmentation model
│
├── data/
│   └── plantguard_data.json  # Local application records (created at runtime)
│
└── src/
    ├── classifier.py         # Image classification
    ├── segmenter.py          # Affected-area segmentation
    ├── gradcam.py            # Grad-CAM integration
    ├── pipeline.py            # Image analysis pipeline
    ├── recommendations.py    # Disease-care recommendations
    ├── gemini_assistant.py   # Gemini-powered farmer assistant
    ├── features.py           # Weather, alerts and advisory features
    ├── storage.py            # JSON storage and backup utilities
    └── ui.py                 # UI helpers
~~~

---

## 🚀 Run Locally

### 1. Clone the repository

~~~bash
git clone https://github.com/Aashusharma2005/PlantGaurd.git
cd PlantGaurd
~~~

### 2. Create a virtual environment

**Windows (PowerShell):**

~~~powershell
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
~~~

If PowerShell blocks activation, run the environment's Python directly:

~~~powershell
.\venv\Scripts\python.exe -m pip install --upgrade pip
~~~

### 3. Install dependencies

~~~bash
pip install -r requirements.txt
~~~

### 4. Configure environment variables

Create a file named .env in the project root. Add your Gemini API key:

~~~env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.1-flash-lite
~~~

Get an API key from [Google AI Studio](https://aistudio.google.com/).

Keep .env private. **Never commit API keys or other secrets to GitHub.**

### 5. Add the trained model files

Place the required model assets in the models/ directory:

- classifier.keras
- class_names.json

For optional affected-area segmentation, also add a compatible:

- segmenter.keras

The model files and class mapping must match the preprocessing and output format expected by the code. The repository does not claim model accuracy or validation metrics; evaluate the trained model on an independent test set before reporting performance.

### 6. Start the application

~~~bash
streamlit run app.py
~~~

The app will open in your browser, usually at http://localhost:8501.

---

## ☁️ Deploy on Streamlit Community Cloud

1. Push the project to a GitHub repository.
2. Open [Streamlit Community Cloud](https://share.streamlit.io/).
3. Connect your GitHub account and choose the PlantGaurd repository.
4. Set the main file path to app.py.
5. Add required secrets in the app's **Settings → Secrets** section, for example:

~~~toml
GEMINI_API_KEY = "your_gemini_api_key"
GEMINI_MODEL = "gemini-3.1-flash-lite"
~~~

6. Deploy the app.

Make sure the trained model files are available to the deployed app. Large model files may need an appropriate external storage or download setup. Also note that local JSON files on hosted environments may not provide permanent storage across rebuilds or restarts; use persistent storage for production use.

---

## 🧠 How the Analysis Works

1. The user uploads a plant-leaf image.
2. The image is prepared for the configured classifier.
3. The classifier returns a predicted class and confidence score.
4. If a compatible segmentation model is available, the app can generate an affected-area estimate.
5. The optional Grad-CAM integration can generate a visual explanation when compatible with the trained model architecture.
6. PlantGuard displays available analysis results and general care recommendations.
7. The Farmer Assistant can answer follow-up questions in Hindi or English.

**Important distinctions:**
- Classification predicts a supported class; it does not guarantee a confirmed diagnosis.
- Model confidence is not disease severity.
- A segmentation percentage is an experimental image-area estimate, not a validated agronomic severity score.
- Grad-CAM is an explanation aid, not a disease mask.

---

## 🔐 Privacy & Responsible Use

- Keep API keys in environment variables or Streamlit Secrets.
- Do not upload private credentials, personal data, or confidential farmer records to a public repository.
- Confirm important disease and treatment decisions with a qualified local agricultural expert or Krishi Vigyan Kendra (KVK).
- Follow registered product labels and local agricultural guidance for any pesticide or chemical treatment.

---

## 🤝 Contributing

Contributions, bug reports, and suggestions are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Make and test your changes.
4. Open a pull request with a clear description.

---

## 👥 Project

**PlantGuard AI** — an academic project exploring the use of AI, deep learning, and computer vision for plant health support.

**Repository:** [Aashusharma2005/PlantGaurd](https://github.com/Aashusharma2005/PlantGaurd)

---

<p align="center">
  <b>🌱 Building smarter tools for healthier plants.</b>
</p>
