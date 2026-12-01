
from dotenv import load_dotenv
from google import genai
import os

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

print("Available Flash models:\n")

for model in client.models.list():
    name = model.name or ""
    actions = model.supported_actions or []

    if "generateContent" in actions and "flash" in name.lower():
        print(name)
