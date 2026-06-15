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

FAILED_FILE = (
    BASE_DIR /
    "Data" /
    "1. Raw" /
    "Youtube" /
    "youtube_failed_transcripts.csv"
)

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

# ==================================================
# SETTINGS
# ==================================================

MAX_VIDEOS_PER_RUN = 10
MIN_DELAY = 2
MAX_DELAY = 5

# ==================================================
# API INSTANCE
# ==================================================

api = YouTubeTranscriptApi()

# ==================================================
# FETCH TRANSCRIPT
# ==================================================

def fetch_transcript(video_id):

    try:

        transcript_list = api.list(video_id)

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

        return full_text, transcript.language_code

    except Exception as e:

        print(
            f"❌ {video_id} | "
            f"{type(e).__name__}"
        )

        return None, None

# ==================================================
# LOAD EXISTING SUCCESSFUL TRANSCRIPTS
# ==================================================

def load_existing_transcripts():

    if OUTPUT_FILE.exists():

        df = pd.read_csv(OUTPUT_FILE)

        processed_ids = set(df["video_id"])

        print(
            f"📂 Existing transcripts found "
            f"({len(processed_ids)})"
        )

        return df, processed_ids

    return pd.DataFrame(), set()

# ==================================================
# LOAD FAILED VIDEOS
# ==================================================

def load_failed_videos():

    if FAILED_FILE.exists():

        df = pd.read_csv(FAILED_FILE)

        failed_ids = set(df["video_id"])

        print(
            f"📂 Existing failed videos found "
            f"({len(failed_ids)})"
        )

        return df, failed_ids

    return pd.DataFrame(), set()

# ==================================================
# SAVE FILES
# ==================================================

def save_transcripts(df):

    df.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8-sig"
    )

def save_failed(df):

    df.to_csv(
        FAILED_FILE,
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

    existing_df, processed_ids = load_existing_transcripts()

    failed_df_existing, failed_ids = load_failed_videos()

    results = []
    failed_results = []

    processed_this_run = 0

    total_videos = len(metadata)

    print(f"\n🎥 Total videos in metadata: {total_videos}")
    print(
        f"🚀 Processing maximum "
        f"{MAX_VIDEOS_PER_RUN} videos this run\n"
    )

    for index, row in metadata.iterrows():

        if processed_this_run >= MAX_VIDEOS_PER_RUN:

            print(
                f"\n🛑 Batch limit reached "
                f"({MAX_VIDEOS_PER_RUN} videos)"
            )

            break

        video_id = row["video_id"]

        if video_id in processed_ids:

            print(
                f"⏭️ Already processed: "
                f"{video_id}"
            )

            continue

        if video_id in failed_ids:

            print(
                f"⏭️ Already failed: "
                f"{video_id}"
            )

            continue

        print(
            f"\n[{processed_this_run + 1}/{MAX_VIDEOS_PER_RUN}] "
            f"Fetching: {video_id}"
        )

        transcript_text, language = fetch_transcript(
            video_id
        )

        processed_this_run += 1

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

            temp_df = pd.concat(
                [
                    existing_df,
                    pd.DataFrame(results)
                ],
                ignore_index=True
            )

            save_transcripts(temp_df)

            print(
                f"✅ Saved transcript "
                f"({language})"
            )

        else:

            failed_results.append({
                "video_id": video_id,
                "creator": row["creator"],
                "title": row["title"],
                "video_url": row["video_url"],
                "failed_at":
                    datetime.now().strftime(
                        "%Y-%m-%d %H:%M:%S"
                    )
            })

            temp_failed = pd.concat(
                [
                    failed_df_existing,
                    pd.DataFrame(failed_results)
                ],
                ignore_index=True
            )

            save_failed(temp_failed)

            print(
                "⚠️ Added to failed list"
            )

        sleep_time = random.uniform(
            MIN_DELAY,
            MAX_DELAY
        )

        print(
            f"⏳ Sleeping "
            f"{sleep_time:.1f}s"
        )

        time.sleep(sleep_time)

    final_df = pd.concat(
        [
            existing_df,
            pd.DataFrame(results)
        ],
        ignore_index=True
    )

    final_failed_df = pd.concat(
        [
            failed_df_existing,
            pd.DataFrame(failed_results)
        ],
        ignore_index=True
    )

    save_transcripts(final_df)
    save_failed(final_failed_df)

    print("\n==============================")
    print(
        f"✅ Total transcripts: "
        f"{len(final_df)}"
    )
    print(
        f"⚠️ Failed videos: "
        f"{len(final_failed_df)}"
    )
    print(
        f"📁 Saved: {OUTPUT_FILE}"
    )
    print(
        f"📁 Failed: {FAILED_FILE}"
    )
    print("==============================\n")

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