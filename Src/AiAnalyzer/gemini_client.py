import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv(Path(__file__).resolve().parents[2] / ".env")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
_client = None


def generate(prompt, model=MODEL):
    global _client
    if _client is None:
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        if not api_key or api_key == "your_gemini_api_key":
            raise RuntimeError(
                "GEMINI_API_KEY is missing or still set to the example placeholder. "
                "Add your Gemini API key to the project-root .env file or set the "
                "GEMINI_API_KEY environment variable, then rerun."
            )
        _client = genai.Client(api_key=api_key)

    response = _client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
        ),
    )
    if not response.text:
        raise RuntimeError(
            "Gemini returned no text. Check the model and API response details, "
            "then rerun."
        )
    return response.text
