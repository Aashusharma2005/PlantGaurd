# PlantGuard AI — Project Starter

A Streamlit prototype aligned with the submitted PlantGuard report: disease classification/confidence, optional segmentation-based affected-area estimate, optional Grad-CAM hook, recommendations, plant registry, crop monitoring, scan history, treatment log, weather awareness, Smart Alerts, follow-up reminders, bilingual rule-based Farmer Assistant, local advisory, expert-support request recording, and JSON backup/restore.

## Run on Windows
1. Open this folder in VS Code.
2. Create and activate a Python 3.11 virtual environment:
   `py -3.11 -m venv venv`
   PowerShell activation may be blocked by policy; you can run commands directly using `.env\Scripts\python.exe`.
3. Install:
   `.env\Scripts\python.exe -m pip install -r requirements.txt`
4. Copy `.env.example` to `.env`, add your OpenWeather API key, then load it in your shell or use `python-dotenv` in a local run configuration.
5. Start:
   `.env\Scripts\python.exe -m streamlit run app.py`

## Important model setup
The app runs without model weights, but image prediction is disabled until `models/classifier.keras` and `models/class_names.json` are supplied. Optional severity requires a compatible `models/segmenter.keras`. Grad-CAM is an optional integration hook; implement `src/gradcam_impl.py` for the exact trained architecture/layer. Do not treat Grad-CAM as a segmentation mask.

## Report alignment / honest status
- Plant records, scan history, treatment logs, reminders, advisory notes, expert request recording and JSON backup/restore use local JSON storage.
- Weather is fetched from OpenWeather when a valid API key and internet are available. Risk alert is a simple humidity/rain awareness rule, not a disease forecast.
- Farmer Assistant is rule-based Hindi/English, not Gemini-powered.
- Expert Support records a request locally; it does not contact a live expert.
- Treatment progress graph / before-after affected-area comparison is not claimed as validated in this starter.
- No model accuracy, dataset size or segmentation score is claimed. Evaluate on an independent test set before reporting metrics.

## Dataset
Keep PlantVillage dataset outside this source ZIP, for example `dataset/PlantVillage-Dataset/raw/color/`. Follow the dataset's license and cite its source in the report. The training script and trained model weights are separate deliverables.
