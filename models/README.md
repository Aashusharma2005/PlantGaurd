# Model files
Place your trained model files here:
- classifier.keras
- class_names.json (JSON array in exactly the model's output order)
- segmenter.keras (optional; single-channel disease-region mask expected)

Do not rename a model unless you update the paths in src/classifier.py / src/segmenter.py.
No trained weights are bundled in this ZIP. Never report accuracy or severity metrics without evaluating the actual model.
