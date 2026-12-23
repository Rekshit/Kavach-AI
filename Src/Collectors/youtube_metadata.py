import googleapiclient.discovery
import pandas as pd
from datetime import datetime, timedelta, timezone
import os
from dotenv import load_dotenv
from pathlib import Path

# Locate a .env file by walking up parent directories; fall back to environment vars
env_path = None
for parent in Path(__file__).resolve().parents:
    candidate = parent / ".env"
    if candidate.exists():
        env_path = candidate
        break

if env_path:
    load_dotenv(dotenv_path=env_path)
    print(f"Loaded .env from {env_path}")
else:
    # Try default locations (current working directory) and rely on os.environ
    load_dotenv()
    print("No .env found in parent directories; falling back to environment variables and local .env if present.")

# 1. Initialize YouTube API Client
API_KEY = os.getenv("YOUTUBE_API_KEY")
if not API_KEY:
    raise ValueError(
        "YOUTUBE_API_KEY not found. Add a .env with YOUTUBE_API_KEY=your_key in the project root or set the environment variable YOUTUBE_API_KEY and re-run the script."
    )

youtube = googleapiclient.discovery.build("youtube", "v3", developerKey=API_KEY)

# 2. Use exact Channel IDs instead of names
creators = {
    "Dhruv Rathee": "UC-CSyyi47VX1lD9zyeABW3w", 
    "TheRedMike": "UCW9A1mvMHxVrGViwx4WCbcQ", 
    "Prabhjot Speaks": "UCHvKJ6u9t9weize9wSSwbBQ",
    "HARSHIT YADAV": "UC0ns0pA6WNxLhVJxJoyWg7Q",
    "Tarun Kumar Kedia": "UC9wtYrne8S_5AVgxGnaz1-w",
    "Aism India": "UCveMk-nhkgojmeUMWndZ8-w",
    "News Pinch": "UCURG8Jv8fpoI_yoK5AAbMMQ",
    "Vijender Masijeevi": "UCMzRxL-KAkGdQ9J3S3XbKxQ",
    "Akshay Dixit": "UCyxmnhV5Qv7foKM7ZrF5V0w",
    "Deepak Thakran Fitness": "UCqEfAnHU5Nlo_aSw4CLdfAA",
    "Acute Facts": "UCk5rCaLPC2zb5szMCA5VAzA",
    "Think With Yash": "UCTlqYXP37sSJL5wE0MEbEYw",
    "Sarthak Documentaries": "UC5fcjujOsqD-126Chn_BAuA"
}

two_months_ago = datetime.now(timezone.utc) - timedelta(days=80)
yt_data = []

print("Starting YouTube data collection...")

for name, channel_id in creators.items():
    print(f"Fetching videos for: {name}")
    try:
        # Step A: Get the 'Uploads' playlist ID for the channel
        ch_request = youtube.channels().list(
            part="contentDetails",
            id=channel_id
        )
        ch_response = ch_request.execute()
        
        if not ch_response.get('items'):
            print(f"Channel ID not found for {name}")
            continue
            
        uploads_playlist_id = ch_response['items'][0]['contentDetails']['relatedPlaylists']['uploads']
        
        # Step B: Paginate through the uploads playlist (up to 200 videos)
        next_page_token = None
        videos_fetched = 0
        max_videos_per_creator = 200
        
        while videos_fetched < max_videos_per_creator:
            pl_request = youtube.playlistItems().list(
                part="snippet",
                playlistId=uploads_playlist_id,
                maxResults=50,  # Max allowed per request
                pageToken=next_page_token
            )
            pl_response = pl_request.execute()
            
            items = pl_response.get('items', [])
            if not items:
                break
                
            for item in items:
                snippet = item['snippet']
                pub_at_str = snippet['publishedAt']
                # Convert YouTube timestamp string to timezone-aware datetime object
                pub_at_dt = datetime.strptime(pub_at_str, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
                
                # Filter by date (Stop if video is older than 60 days)
                if pub_at_dt < two_months_ago:
                    continue
                
                video_id = snippet['resourceId']['videoId']
                yt_data.append({
                    'video_id': video_id,
                    'platform': 'YouTube',
                    'creator': name,
                    'title': snippet['title'],
                    'description': snippet['description'],
                    'published_at': pub_at_str,
                    'video_url': f"https://www.youtube.com/watch?v={video_id}"
                })
                videos_fetched += 1
                
            next_page_token = pl_response.get('nextPageToken')
            if not next_page_token:
                break  # No more videos left in the channel
                
    except Exception as e:
        print(f"Error fetching data for {name}: {e}")

# 4. Save results (Append new videos, remove duplicates, keep sorted)

output_file = "Data/1. Raw/YouTube/youtube_metadata.csv"

new_df = pd.DataFrame(yt_data)

if os.path.exists(output_file):
    old_df = pd.read_csv(output_file)

    # Combine old and new data
    combined_df = pd.concat([old_df, new_df], ignore_index=True)

    # Remove duplicate videos
    combined_df.drop_duplicates(
        subset=["video_id"],
        keep="first",
        inplace=True
    )
else:
    combined_df = new_df

# Convert date column for sorting
combined_df["published_at"] = pd.to_datetime(combined_df["published_at"])

# Keep creators in the order defined above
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

combined_df["creator"] = pd.Categorical(
    combined_df["creator"],
    categories=creator_order,
    ordered=True
)

# Sort by creator and then newest videos first
combined_df = combined_df.sort_values(
    by=["creator", "published_at"],
    ascending=[True, False]
)

# Convert back to string format before saving
combined_df["published_at"] = combined_df["published_at"].dt.strftime("%Y-%m-%dT%H:%M:%SZ")

# Save
combined_df.to_csv(output_file, index=False)

print(f"Total videos stored: {len(combined_df)}")
print(f"Saved to: {output_file}")