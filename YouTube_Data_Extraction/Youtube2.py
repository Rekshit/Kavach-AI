from youtube_transcript_api import YouTubeTranscriptApi
import pandas as pd
from datetime import datetime
import os

OUTPUT_DIR = "kavach_datasets"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def fetch_transcript(video_id):
    try:
        api = YouTubeTranscriptApi()

        # STEP 1: Try ANY available transcript (BEST FIX)
        transcript = api.fetch(video_id)

        return [
            {
                "video_id": video_id,
                "start_time": item.start,
                "duration": item.duration,
                "text": item.text
            }
            for item in transcript
        ]

    except Exception as e:
        print(f"⚠️ Primary fetch failed for {video_id}: {str(e)}")

        # STEP 2: Fallback manual language detection
        try:
            api = YouTubeTranscriptApi()

            # list available transcripts
            transcript_list = api.list(video_id)

            # try first available transcript automatically
            for t in transcript_list:
                try:
                    transcript = t.fetch()
                    print(f"✅ Fallback used language: {t.language_code}")

                    return [
                        {
                            "video_id": video_id,
                            "start_time": item.start,
                            "duration": item.duration,
                            "text": item.text
                        }
                        for item in transcript
                    ]
                except:
                    continue

        except Exception as e2:
            print(f"❌ Fallback failed: {str(e2)}")

        return []


def batch(video_ids):
    all_data = []

    for vid in video_ids:
        print(f"🔄 Processing: {vid}")
        all_data.extend(fetch_transcript(vid))

    return all_data


def save(data):
    if not data:
        print("⚠️ No data found")
        return

    df = pd.DataFrame(data)
    df["ingested_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    file = f"{OUTPUT_DIR}/transcripts_{datetime.now().strftime('%Y-%m-%d')}.csv"
    df.to_csv(file, index=False, encoding="utf-8")

    print(f"✅ Saved: {file}")


if __name__ == "__main__":

    video_ids = [
        "8TtKl742Fkw",
        "7nGN11DW-b0",
        "wBCb34EYoe8",
        "BHaKSLi2r-c",
        "aOWNe1qtwNg",
        "WI-m7iIE-Jg"
    ]

    print("🚀 Kavach AI pipeline started...\n")

    data = batch(video_ids)
    save(data)

    print("\n🎯 Done!")