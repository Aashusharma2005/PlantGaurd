
from dotenv import load_dotenv
from google import genai
import os

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.1-flash-lite"
)

try:
    response = client.models.generate_content(
        model=model,
        contents="Reply with only: PlantGuard Gemini is working."
    )
    print(response.text)

except Exception as e:
    print("Gemini test failed:", e)
