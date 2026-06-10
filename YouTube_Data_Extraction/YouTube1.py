import googleapiclient.discovery
import pandas as pd
from datetime import datetime, timedelta, timezone
import os
from dotenv import load_dotenv
from pathlib import Path

# Load .env from the project root (parent directory)
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

# 1. Initialize YouTube API Client
API_KEY = os.getenv("YOUTUBE_API_KEY")
if not API_KEY:
    raise ValueError("YOUTUBE_API_KEY not found in .env file")

youtube = googleapiclient.discovery.build("youtube", "v3", developerKey=API_KEY)

# 2. Use exact channel names or keywords to broaden the search safely
search_targets = [
    "Dhruv Rathee", 
    "TheRedMike", 
    "Prabhjot Speaks",
    "HARSHIT YADAV"
]

# 3. FIX: Use timezone-aware UTC datetime to eliminate the deprecation warning
two_months_ago = (datetime.now(timezone.utc) - timedelta(days=60)).isoformat()
yt_data = []

print("Starting YouTube data collection...")

for target in search_targets:
    # We search for videos from these specific independent channels
    request = youtube.search().list(
        part="snippet",
        q=target,  # Searching by name ensures high recall for recent videos
        maxResults=200,
        publishedAfter=two_months_ago,
        order="date"  # Brings newest content first
    )
    response = request.execute()
    
    for item in response.get('items', []):
        # Ensure it's a video or live stream layout
        if item['id'].get('videoId'):
            yt_data.append({
                'platform': 'YouTube',
                'creator': target,
                'title': item['snippet']['title'],
                'description': item['snippet']['description'],
                'published_at': item['snippet']['publishedAt'],
                'video_url': f"https://youtube.com{item['id']['videoId']}"
            })

# 4. Save results
df_yt = pd.DataFrame(yt_data)
if not df_yt.empty:
    df_yt.to_csv('YouTube_Data_Extraction/youtube_independent_news.csv', index=False)
    print(f"Success! Collected {len(df_yt)} YouTube records!")
else:
    print("Collected 0 records. Please double-check if your API Key is valid and active.")
