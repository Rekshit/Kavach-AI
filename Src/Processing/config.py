"""
=========================================================
KAVACH AI - CONFIGURATION
=========================================================

Author : Rekshit
Project : KavachAI
Description :
Central configuration file for the entire preprocessing
pipeline.

Only edit this file if you want to change:

- Model
- Paths
- Categories
- Chunk size
- Retry attempts
- AI parameters

All other scripts will import values from here.
=========================================================
"""

from pathlib import Path

# =========================================================
# PROJECT PATHS
# =========================================================

# Project Root
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# ---------------- RAW DATA ---------------- #

RAW_DATA_DIR = BASE_DIR / "Data" / "1. Raw"

INPUT_CSV = RAW_DATA_DIR / "youtube_transcripts.csv"

# ---------------- PROCESSED DATA ---------------- #

PROCESSED_DIR = BASE_DIR / "Data" / "2. Processed"

METADATA_FILE = PROCESSED_DIR / "metadata.csv"

CHUNK_FILE = PROCESSED_DIR / "chunks.csv"

EMBEDDING_FILE = PROCESSED_DIR / "embeddings.parquet"

# ---------------- LOGS ---------------- #

LOG_DIR = BASE_DIR / "Data" / "Logs"

ERROR_LOG = LOG_DIR / "errors.log"

RESPONSE_LOG = LOG_DIR / "responses.log"

# ---------------- VECTOR DATABASE ---------------- #

VECTOR_DB_DIR = BASE_DIR / "Data" / "VectorDB"

# Create folders automatically
for folder in [
    PROCESSED_DIR,
    LOG_DIR,
    VECTOR_DB_DIR
]:
    folder.mkdir(parents=True, exist_ok=True)

# =========================================================
# OLLAMA SETTINGS
# =========================================================

# Change ONLY this line if switching models

MODEL_NAME = "qwen3:8b"

# For testing on slow hardware:
# MODEL_NAME = "llama3.2:1b"

OLLAMA_HOST = "http://127.0.0.1:11434"

# =========================================================
# PROCESSING SETTINGS
# =========================================================

# True = process only first N rows
TEST_MODE = True

# Number of rows when TEST_MODE=True
TEST_ROWS = 10

# Save progress after every N videos
SAVE_EVERY = 1

# Seconds between requests
REQUEST_DELAY = 1

# Retry if model fails
MAX_RETRIES = 3

# Timeout (seconds)
TIMEOUT = 120

# =========================================================
# CHUNK SETTINGS
# =========================================================

# Approximate characters per chunk
CHUNK_SIZE = 1000

# Overlap keeps context between chunks
CHUNK_OVERLAP = 200

# =========================================================
# AI SETTINGS
# =========================================================

# Only first part of transcript is needed
# for metadata extraction

MAX_TRANSCRIPT_CHARACTERS = 1800

# Temperature
# Lower = more consistent

TEMPERATURE = 0.2

# =========================================================
# LANGUAGE SUPPORT
# =========================================================

SUPPORTED_LANGUAGES = [

    "English",

    "Hindi",

    "Hinglish"

]

# =========================================================
# MAIN CATEGORIES
# =========================================================

MAIN_CATEGORIES = [

    "Cyber Security",

    "Crime",

    "Governance",

    "Social Issues",

    "Humanitarian",

    "Consumer Rights",

    "Education",

    "Health",

    "Technology",

    "Environment",

    "Economy",

    "Other"

]

# =========================================================
# SUBCATEGORIES
# =========================================================

SUBCATEGORIES = {

    "Cyber Security": [

        "UPI Fraud",

        "OTP Scam",

        "Phishing",

        "Identity Theft",

        "Digital Arrest Scam",

        "Malware",

        "Ransomware",

        "Fake Apps",

        "Cyber Awareness"

    ],

    "Crime": [

        "Financial Fraud",

        "Scam",

        "Theft",

        "Money Laundering",

        "Forgery"

    ],

    "Governance": [

        "Corruption",

        "Bribery",

        "Judiciary",

        "Government Policy",

        "Election"

    ],

    "Social Issues": [

        "Poverty",

        "Employment",

        "Education",

        "Women Safety",

        "Child Safety",

        "Social Justice"

    ],

    "Humanitarian": [

        "Disaster",

        "Relief",

        "NGO",

        "Fund Raising",

        "Emergency"

    ],

    "Consumer Rights": [

        "Consumer Complaint",

        "Misleading Advertisement",

        "Product Safety"

    ],

    "Education": [

        "Exam Scam",

        "Scholarship",

        "Digital Learning"

    ],

    "Health": [

        "Medical Fraud",

        "Mental Health",

        "Public Health"

    ],

    "Technology": [

        "AI",

        "Privacy",

        "Data Protection"

    ],

    "Environment": [

        "Pollution",

        "Climate",

        "Forest"

    ],

    "Economy": [

        "Inflation",

        "Banking",

        "Tax"

    ],

    "Other": []

}

# =========================================================
# RISK LEVELS
# =========================================================

RISK_LEVELS = [

    "Low",

    "Medium",

    "High"

]

# =========================================================
# OUTPUT FIELDS
# =========================================================

OUTPUT_COLUMNS = [

    "video_id",

    "title",

    "channel",

    "upload_date",

    "language",

    "main_category",

    "subcategories",

    "keywords",

    "mentioned_platforms",

    "named_entities",

    "risk_level",

    "summary"

]