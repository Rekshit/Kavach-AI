import json
import time
from pathlib import Path

import ollama
import pandas as pd
from tqdm import tqdm


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent.parent

INPUT_FILE = (
    BASE_DIR
    / "Data"
    / "1. Raw" / "YouTube"
    / "youtube_transcripts.csv"
)

OUTPUT_FILE = (
    BASE_DIR
    / "Data"
    / "2. Processed"
    / "YouTube"
    / "categorized_transcripts.csv"
)

LOG_FILE = (
    BASE_DIR
    / "Data"
    / "2. Processed"
    / "categorization_errors.txt"
)

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

# ============================================================
# SETTINGS
# ============================================================

MODEL = "llama3.2:1b"

TEST_MODE = True      # False = process all transcripts
TEST_ROWS = 10

CATEGORIES = [
    "Cyber Crime",
    "Financial Fraud",
    "UPI Fraud",
    "OTP Scam",
    "Phishing",
    "Investment Scam",
    "Identity Theft",
    "Social Engineering",
    "Digital Arrest Scam",
    "Online Safety",
    "Consumer Rights",
    "Government Advisory",
    "Social Awareness",
    "Other"
]

# ============================================================
# LOAD DATA
# ============================================================

df = pd.read_csv(INPUT_FILE)

if TEST_MODE:
    df = df.head(TEST_ROWS)

# ============================================================
# RESUME SUPPORT
# ============================================================

if OUTPUT_FILE.exists():
    completed = pd.read_csv(OUTPUT_FILE)
    done_ids = set(completed["video_id"])

else:
    completed = pd.DataFrame()
    done_ids = set()

# ============================================================
# CATEGORY FUNCTION
# ============================================================

def classify(title, transcript):

    sample = str(transcript)[:1500]

    prompt = f"""
You are an expert cybersecurity analyst.

The transcript can be in:

- Hindi
- English
- Hinglish

Understand every language naturally.

Your task:

1. Read title.
2. Read transcript.
3. Select ALL matching categories.
4. Write a short English summary.

Available Categories:

{", ".join(CATEGORIES)}

Return ONLY valid JSON.

Example:

{{
    "categories":[
        "UPI Fraud",
        "Phishing"
    ],
    "summary":"Explains fake banking calls and OTP scams."
}}

TITLE:
{title}

TRANSCRIPT:

{sample}
"""

    response = ollama.chat(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response["message"]["content"]

# ============================================================
# PROCESS
# ============================================================

rows = []

for _, row in tqdm(df.iterrows(), total=len(df)):

    if row["video_id"] in done_ids:
        continue

    try:

        answer = classify(
            row["title"],
            row["transcript"]
        )

        print("\n----------------------------")
        print(answer)
        print("----------------------------\n")

        data = json.loads(answer)

        rows.append({

            **row.to_dict(),

            "categories": ", ".join(
                data.get("categories", [])
            ),

            "summary": data.get(
                "summary",
                ""
            )

        })

    except Exception as e:

        with open(LOG_FILE, "a", encoding="utf8") as f:

            f.write("\n\n====================\n")

            f.write(str(row["video_id"]))

            f.write("\n")

            f.write(str(e))

        rows.append({

            **row.to_dict(),

            "categories": "",

            "summary": ""

        })

    pd.concat(
        [
            completed,
            pd.DataFrame(rows)
        ],
        ignore_index=True
    ).to_csv(
        OUTPUT_FILE,
        index=False
    )

    time.sleep(1)

print("\nFinished!")