import re
from youtube_transcript_api import YouTubeTranscriptApi


def extract_video_id(url: str) -> str:
    """Extract YouTube video ID from standard, short, or shorts URLs."""
    patterns = [
        r"(?:v=|\/)([0-9A-Za-z_-]{11}).*",
        r"youtu\.be\/([0-9A-Za-z_-]{11})",
        r"shorts\/([0-9A-Za-z_-]{11})",
    ]
    for pattern in patterns:
        match = re.search(pattern, url.strip())
        if match:
            return match.group(1)
    raise ValueError("Invalid YouTube URL. Please paste a valid video link.")


def fetch_transcript(url: str) -> str:
    """Fetch transcript text for a YouTube video (supports old & new API versions)."""
    video_id = extract_video_id(url)

    try:
        # Newer youtube-transcript-api (v1.x+)
        if hasattr(YouTubeTranscriptApi, "fetch"):
            api = YouTubeTranscriptApi()
            fetched = api.fetch(video_id, languages=["en", "hi"])
            return " ".join(snippet.text for snippet in fetched)
        # Older youtube-transcript-api (v0.6.x)
        transcript_list = YouTubeTranscriptApi.get_transcript(
            video_id, languages=["en", "hi"]
        )
        return " ".join(item["text"] for item in transcript_list)
    except Exception as e:
        raise RuntimeError(
            f"Transcript fetch nahi ho paya (shayad captions disabled hain): {e}"
        )
