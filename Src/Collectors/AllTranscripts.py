import pandas as pd
from pathlib import Path

# =====================================================
# CONFIGURATION
# =====================================================

# Change this path to your CSV file
INPUT_CSV = Path(r"Data/1. Raw/YouTube/youtube_transcripts.csv")

# Output text file
OUTPUT_FILE = Path(r"Data/2. Processed/YouTube/all_transcripts.txt")

# Name of the transcript column
TRANSCRIPT_COLUMN = "transcript"

# =====================================================
# LOAD CSV
# =====================================================

print("Loading CSV...")

df = pd.read_csv(INPUT_CSV, encoding="utf-8-sig")

print(f"Loaded {len(df)} rows.")

# =====================================================
# WRITE ALL TRANSCRIPTS
# =====================================================

count = 0

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:

    for transcript in df[TRANSCRIPT_COLUMN].fillna(""):

        transcript = str(transcript).strip()

        if transcript:

            f.write(transcript)
            f.write("\n\n")      # blank line between transcripts

            count += 1

print(f"\nDone!")
print(f"Saved {count} transcripts.")
print(f"Output file: {OUTPUT_FILE.resolve()}")