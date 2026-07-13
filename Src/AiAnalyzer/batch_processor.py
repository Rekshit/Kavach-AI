import math
from pathlib import Path

import pandas as pd

from gemini_client import generate
from prompts import BATCH_PROMPT

# ======================================================
# CONFIG
# ======================================================

BATCH_SIZE = 25

BASE_DIR = Path(__file__).resolve().parent.parent.parent

CSV_FILE = (
    BASE_DIR /
    "Data" /
    "1. Raw" /
    "YouTube" /
    "youtube_transcripts.csv"
)

OUTPUT_FOLDER = (
    BASE_DIR /
    "Data" /
    "2. Processed" /
    "YouTube" /
    "Summaries"
)

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

# ======================================================
# LOAD CSV
# ======================================================

print("Loading transcripts...")

df = pd.read_csv(CSV_FILE)

df = df.dropna(subset=["transcript"])

df = df[df["transcript"].str.strip() != ""]

df = df.reset_index(drop=True)

total = len(df)

total_batches = math.ceil(total / BATCH_SIZE)

print(f"{total} transcripts found.")
print(f"{total_batches} batches will be processed.\n")

# ======================================================
# PROCESS
# ======================================================

for batch in range(total_batches):

    summary_file = OUTPUT_FOLDER / f"summary_{batch+1:03d}.txt"

    # Resume support
    if summary_file.exists():
        print(f"Skipping Batch {batch+1}")
        continue

    start = batch * BATCH_SIZE
    end = min(start + BATCH_SIZE, total)

    rows = df.iloc[start:end]

    print("=" * 60)
    print(f"Batch {batch+1}/{total_batches}")
    print(f"Videos {start+1} -> {end}")

    transcript_text = ""

    for i, row in rows.iterrows():

        transcript_text += f"""
======================================================
VIDEO {i+1}

Title:
{row['title']}

Creator:
{row['creator']}

Published:
{row['published_at']}

Video URL:
{row['video_url']}

Transcript:

{row['transcript']}

"""

    prompt = BATCH_PROMPT.format(transcript_text)

    print("Sending to Gemini...")

    try:

        result = generate(prompt)

        with open(summary_file, "w", encoding="utf-8") as f:
            f.write(result)

        print(f"Saved {summary_file.name}\n")

    except Exception as e:

        print("\nERROR\n")
        print(e)
        break

print("\nFinished.")