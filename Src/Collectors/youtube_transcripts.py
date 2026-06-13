from youtube_transcript_api import YouTubeTranscriptApi
import pandas as pd
from datetime import datetime
from pathlib import Path
import random
import time

# ==================================================
# PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent.parent

METADATA_FILE = (
    BASE_DIR /
    "Data" /
    "1. Raw" /
    "Youtube" /
    "youtube_metadata.csv"
)

OUTPUT_FILE = (
    BASE_DIR /
    "Data" /
    "1. Raw" /
    "Youtube" /
    "youtube_transcripts.csv"
)

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

# ==================================================
# SINGLE API INSTANCE
# ==================================================

api = YouTubeTranscriptApi()

# ==================================================
# FETCH TRANSCRIPT
# ==================================================

def fetch_transcript(video_id):

    try:

        transcript_list = api.list(video_id)

        # Priority:
        # Hindi → English → Any available transcript

        try:

            transcript = transcript_list.find_transcript(
                ["hi", "en"]
            )

        except:

            try:

                transcript = transcript_list.find_generated_transcript(
                    ["hi", "en"]
                )

            except:

                transcript = next(iter(transcript_list))

        data = transcript.fetch()

        full_text = " ".join(
            item.text.replace("\n", " ").strip()
            for item in data
        )

        return (
            full_text,
            transcript.language_code
        )

    except Exception as e:

        print(
            f"❌ {video_id} | "
            f"{type(e).__name__}: {e}"
        )

        return None, None

# ==================================================
# LOAD PREVIOUS DATA
# ==================================================

def load_existing():

    if OUTPUT_FILE.exists():

        df = pd.read_csv(OUTPUT_FILE)

        processed_ids = set(df["video_id"])

        print(
            f"📂 Existing transcript file found."
        )

        print(
            f"📂 Already processed "
            f"{len(processed_ids)} videos.\n"
        )

        return df, processed_ids

    return pd.DataFrame(), set()

# ==================================================
# SAVE CHECKPOINT
# ==================================================

def save_checkpoint(df):

    df.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8-sig"
    )

# ==================================================
# MAIN PIPELINE
# ==================================================

def build_transcript_dataset():

    if not METADATA_FILE.exists():

        raise FileNotFoundError(
            f"Metadata file not found:\n"
            f"{METADATA_FILE}"
        )

    metadata = pd.read_csv(METADATA_FILE)

    existing_df, processed_ids = load_existing()

    results = []

    total_videos = len(metadata)

    print(f"🎥 Total videos: {total_videos}\n")

    for index, row in metadata.iterrows():

        video_id = row["video_id"]

        if video_id in processed_ids:

            print(
                f"⏭️ Skipping already processed "
                f"{video_id}"
            )

            continue

        print(
            f"[{index+1}/{total_videos}] "
            f"Fetching: {video_id}"
        )

        transcript_text, language = fetch_transcript(
            video_id
        )

        if transcript_text is not None:

            record = {
                "video_id": video_id,
                "creator": row["creator"],
                "title": row["title"],
                "published_at": row["published_at"],
                "video_url": row["video_url"],
                "transcript": transcript_text,
                "transcript_length": len(
                    transcript_text
                ),
                "transcript_language": language,
                "transcript_fetched_at":
                    datetime.now().strftime(
                        "%Y-%m-%d %H:%M:%S"
                    )
            }

            results.append(record)

            # Save after every success
            temp_df = pd.concat(
                [
                    existing_df,
                    pd.DataFrame(results)
                ],
                ignore_index=True
            )

            save_checkpoint(temp_df)

            print(
                f"✅ Saved transcript | "
                f"{language}"
            )

        # Random delay
        sleep_time = random.uniform(2, 5)

        print(f"⏳ Sleeping {sleep_time:.1f}s")
        time.sleep(sleep_time)

        # Cooldown after every 25 videos
        if (index + 1) % 25 == 0:
            print("🛑 Cooling down for 60 seconds...")
            time.sleep(60)

    final_df = pd.concat(
        [
            existing_df,
            pd.DataFrame(results)
        ],
        ignore_index=True
    )

    save_checkpoint(final_df)

    print("\n===========================")
    print(
        f"✅ Total transcripts: "
        f"{len(final_df)}"
    )
    print(f"📁 Saved: {OUTPUT_FILE}")
    print("===========================\n")

# ==================================================
# RUN
# ==================================================

if __name__ == "__main__":

    print(
        "\n🚀 Kavach AI Transcript Pipeline\n"
    )

    build_transcript_dataset()

    print(
        "\n🎯 Pipeline Completed Successfully"
    )