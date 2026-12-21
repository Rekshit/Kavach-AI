from google import genai

# Paste your Gemini API key here temporarily
API_KEY = "YOUR_GEMINI_API_KEY"

client = genai.Client(api_key=API_KEY)

def generate(prompt, model="gemini-2.5-flash"):
    response = client.models.generate_content(
        model=model,
        contents=prompt
    )
    return response.text