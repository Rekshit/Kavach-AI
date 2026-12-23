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
    "YouTube" /
    "youtube_metadata.csv"
)

OUTPUT_FILE = (
    BASE_DIR /
    "Data" /
    "1. Raw" /
    "YouTube" /
    "youtube_transcripts.csv"
)

FAILED_FILE = (
    BASE_DIR /
    "Data" /
    "1. Raw" /
    "YouTube" /
    "youtube_failed_transcripts.csv"
)

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

# ==================================================
# SETTINGS
# ==================================================

MAX_VIDEOS_PER_RUN = 25
MIN_DELAY = 1
MAX_DELAY = 2

# ==================================================
# API INSTANCE
# ==================================================

import os
from dotenv import load_dotenv
from youtube_transcript_api.proxies import GenericProxyConfig

load_dotenv(BASE_DIR / ".env")

PROXY = os.getenv("TRANSCRIPT_PROXY")
api = YouTubeTranscriptApi(
    proxy_config=GenericProxyConfig(http_url=PROXY, https_url=PROXY) if PROXY else None
)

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

        return full_text, transcript.language_code, "success"

    except Exception as e:

        error_name = type(e).__name__

        print(f"❌ {video_id} | {error_name}")

        # Permanent failures
        if error_name in ("IpBlocked", "RequestBlocked"):
            # Stop now; saved rows are kept and the next run resumes here.
            raise SystemExit("YouTube blocked this IP. Will resume next run.")

        permanent_errors = [
            "TranscriptsDisabled",
            "NoTranscriptFound",
            "VideoUnavailable",
            "VideoUnplayable",
            "AgeRestricted"

        ]

        if error_name in permanent_errors:
            return None, None, "permanent"

        # Everything else is temporary
        return None, None, "temporary"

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

    for index, row in metadata.sort_values("published_at", ascending=False).iterrows():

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
        
        transcript_text, language, status = fetch_transcript(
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

            temp_df.drop_duplicates(
                subset=["video_id"],
                keep="first",
                inplace=True
            )

            temp_df["published_at"] = pd.to_datetime(
                temp_df["published_at"]
            )

            creator_order = [
                "Dhruv Rathee",
                "TheRedMike",
                "Prabhjot Speaks",
                "HARSHIT YADAV",
                "Tarun Kumar Kedia",
                "Aism India",
                "News Pinch",
                "Vijender Masijeevi",
                "Akshay Dixit",
                "Deepak Thakran Fitness",
                "Acute Facts",
                "Think With Yash",
                "Sarthak Documentaries"
                ]

            temp_df["creator"] = pd.Categorical(
                temp_df["creator"],
                categories=creator_order,
                ordered=True
            )

            temp_df = temp_df.sort_values(
                by=["creator", "published_at"],
                ascending=[True, False]
            )

            temp_df["published_at"] = temp_df[
                "published_at"
            ].dt.strftime("%Y-%m-%dT%H:%M:%SZ")

            save_transcripts(temp_df)

            print(
                f"✅ Saved transcript "
                f"({language})"
            )

        elif status == "permanent":
            
            failed_results.append({
                "video_id": video_id,
                "creator": row["creator"],
                "title": row["title"],
                "video_url": row["video_url"],
                "failed_at": datetime.now().strftime(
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
                "⚠️ Transcript permanently unavailable"
            )

        else:
            print(
                "🔄 Temporary failure - will retry next run"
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

    # ==================================================
    # FINAL SAVE WITH SORTING
    # ==================================================

    final_df = pd.concat(
        [
            existing_df,
            pd.DataFrame(results)
        ],
        ignore_index=True
    )

    # Remove duplicates just in case
    final_df.drop_duplicates(
        subset=["video_id"],
        keep="first",
        inplace=True
    )

    # Convert date for sorting
    final_df["published_at"] = pd.to_datetime(
        final_df["published_at"]
    )

    # Same creator order as metadata file
    creator_order = [
        "Dhruv Rathee",
        "TheRedMike",
        "Prabhjot Speaks",
        "HARSHIT YADAV",
        "Tarun Kumar Kedia",
        "Aism India",
        "News Pinch",
        "Vijender Masijeevi",
        "Akshay Dixit",
        "Deepak Thakran Fitness",
        "Acute Facts",
        "Think With Yash",
        "Sarthak Documentaries"
        ]
    
    final_df["creator"] = pd.Categorical(
        final_df["creator"],
        categories=creator_order,
        ordered=True
    )

    # Sort by creator and newest first
    final_df = final_df.sort_values(
        by=["creator", "published_at"],
        ascending=[True, False]
    )

    # Convert back to string
    final_df["published_at"] = final_df[
        "published_at"
    ].dt.strftime("%Y-%m-%dT%H:%M:%SZ")

    # Failed file
    final_failed_df = pd.concat(
        [
            failed_df_existing,
            pd.DataFrame(failed_results)
        ],
        ignore_index=True
    )

    final_failed_df.drop_duplicates(
        subset=["video_id"],
        keep="first",
        inplace=True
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
