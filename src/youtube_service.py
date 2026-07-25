# youtube_service.py
"""
Educational YouTube Recommendations Engine + Video Summarization (Phase 6) - Stable Groq Version
==============================================================================================
- Educational video recommendations (YouTube Data API v3)
- Video transcript summarization (youtube_transcript_api + ChatGroq / Llama3.3)
"""

import re
import json
from typing import List, Dict, Optional
import time
import os
import ssl

# تعطيل البروكسي لو موجود
os.environ.pop('HTTP_PROXY', None)
os.environ.pop('HTTPS_PROXY', None)
os.environ.pop('http_proxy', None)
os.environ.pop('https_proxy', None)

# تجاوز مشكلة الشهادات مؤقتًا
ssl._create_default_https_context = ssl._create_unverified_context

try:
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
except ImportError:
    build = None
    HttpError = Exception

# For Transcript
try:
    from youtube_transcript_api import YouTubeTranscriptApi
except ImportError:
    YouTubeTranscriptApi = None

import config


class YouTubeRecommender:
    """Service layer for fetching best educational videos."""

    MIN_DURATION_SECONDS = 180
    MAX_RESULTS_TO_SCAN = 12
    TOP_N = 3

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or config.YOUTUBE_API_KEY
        self._youtube = None

    def _get_client(self):
        if build is None:
            raise RuntimeError("Install: pip install google-api-python-client")
        if not self.api_key or self.api_key.startswith("YOUR_"):
            raise ValueError("YouTube API key is invalid or missing in settings.")
        
        if self._youtube is None:
            self._youtube = build("youtube", "v3", developerKey=self.api_key)
        return self._youtube

    def _parse_duration(self, duration_str: str) -> int:
        """Convert ISO 8601 format (e.g., PT15M33S) to seconds."""
        match = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', duration_str)
        if not match:
            return 0
        hours = int(match.group(1)) if match.group(1) else 0
        minutes = int(match.group(2)) if match.group(2) else 0
        seconds = int(match.group(3)) if match.group(3) else 0
        return hours * 3600 + minutes * 60 + seconds

    def get_recommendations(self, query: str) -> List[Dict]:
        """Search for educational videos and filter based on duration and quality."""
        try:
            youtube = self._get_client()
        except Exception as e:
            print(f"⚠️ [YouTube API] Failed to initialize client: {e}")
            return []

        search_query = f"{query} educational tutorial"
        try:
            # 1. Initial search for videos
            search_response = youtube.search().list(
                q=search_query,
                part="id,snippet",
                maxResults=self.MAX_RESULTS_TO_SCAN,
                type="video",
                videoEmbeddable="true",
                relevanceLanguage="ar"
            ).execute()

            video_ids = [item["id"]["videoId"] for item in search_response.get("items", [])]
            if not video_ids:
                return []

            # 2. Fetch video details (duration and statistics)
            videos_response = youtube.videos().list(
                id=",".join(video_ids),
                part="contentDetails,statistics,snippet"
            ).execute()

            filtered_videos = []
            for item in videos_response.get("items", []):
                duration_sec = self._parse_duration(item["contentDetails"]["duration"])
                
                # Skip very short videos (Shorts)
                if duration_sec < self.MIN_DURATION_SECONDS:
                    continue

                view_count = int(item["statistics"].get("viewCount", 0))
                
                filtered_videos.append({
                    "title": item["snippet"]["title"],
                    "video_id": item["id"],
                    "url": f"https://www.youtube.com/watch?v={item['id']}",
                    "thumbnail": item["snippet"]["thumbnails"]["medium"]["url"],
                    "channel_title": item["snippet"]["channelTitle"],
                    "duration_seconds": duration_sec,
                    "views": view_count
                })

            # Sort videos by view count and select the best ones
            filtered_videos.sort(key=lambda x: x["views"], reverse=True)
            return filtered_videos[:self.TOP_N]

        except HttpError as e:
            print(f"🛑 [YouTube API] Error while fetching data: {e}")
            return []
        except Exception as e:
            print(f"⚠️ [YouTube API] Unexpected error: {e}")
            return []


class YouTubeTranscriptSummarizer:
    """Summarize YouTube video transcripts using Transcript API + Fast and Stable Groq"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or config.YOUTUBE_API_KEY
        self._youtube = None
        
        # Replace summarization with fast, stable Groq (already in your settings)
        try:
            from langchain_groq import ChatGroq
            self.llm = ChatGroq(
                model=config.LLM_MODEL_NAME,  # Will use default llama-3.3-70b-versatile
                temperature=config.TEMPERATURE,
                api_key=config.GROQ_API_KEY,
            )
        except Exception as e:
            print(f"⚠️ Failed to load Groq for summarization: {e}")
            self.llm = None

    def _get_transcript(self, url: str) -> str:
        if YouTubeTranscriptApi is None:
            return "youtube_transcript_api library is not installed."

        try:
            match = re.search(r"(?:v=|youtu\.be/)([a-zA-Z0-9_-]{11})", url)
            if not match:
                return "Invalid YouTube link."

            video_id = match.group(1)

            api = YouTubeTranscriptApi()

            try:
                transcript = api.fetch(video_id, languages=["ar"])
            except Exception:
                transcript = api.fetch(video_id, languages=["en"])

            return " ".join(chunk.text for chunk in transcript)

        except Exception as e:
            return f"Failed to extract transcript: {e}"

    def summarize(self, url: str) -> Dict:
        """Professional summarization based on the exact required structure, with ultra-fast speed"""
        transcript_text = self._get_transcript(url)
        if len(transcript_text) < 50 or not self.llm:
            return {"error": "Failed to extract sufficient text or LLM unavailable."}

        prompt = f"""
You are a professional educational video summarizer. Summarize the following text in Arabic using exactly this structure:

**Executive Summary** (Brief executive summary)
**Key Points** (Numbered key points)
**Important Details** (Important details)
**Final Conclusion** (Conclusion and recommendations)

Text:
{transcript_text[:12000]}
"""

        try:
            # Using the unified tracking tool for performance and token monitoring automatically if desired,
            # or run direct invocation
            response = self.llm.invoke(prompt)
            summary = response if isinstance(response, str) else response.content if hasattr(response, 'content') else str(response)
            return {"success": True, "summary": summary, "transcript_length": len(transcript_text)}
        except Exception as e:
            return {"error": f"Error during summarization: {e}"}


# ====================== Export ======================
# Export ready-to-use objects for UI service in app.py directly
youtube_recommender = YouTubeRecommender()
transcript_summarizer = YouTubeTranscriptSummarizer()