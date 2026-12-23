# Kavach AI

## Setup
1. `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and replace the placeholders with your YouTube Data API v3 and Gemini API keys. `.env` is ignored by Git; never commit it.
3. `python run.py` (full pipeline) or `python run.py --feed-only` (rebuild site data).
4. Open `web/index.html`.

## Automate (Windows, your own PC)
`schtasks /create /tn KavachAI /sc hourly /mo 2 /tr "C:\path\to\auto_run.bat"`

Transcripts run locally because YouTube commonly blocks cloud server IPs.

## Publish
GitHub repo > Settings > Pages > Source: GitHub Actions. Then push.
