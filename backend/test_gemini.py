import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai

# Find the .env file in the same folder as this script
backend_folder = Path(__file__).resolve().parent
env_path = backend_folder / ".env"

load_dotenv(env_path, override=True)

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError(f"API key not found. Check this file: {env_path}")

print("API key loaded successfully!")

client = genai.Client(api_key=api_key)

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Reply with: Gemini connection successful!"
)

print("Gemini response:", response.text)

