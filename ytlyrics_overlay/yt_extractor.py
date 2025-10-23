from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, Dict, Any, Tuple
import yt_dlp


@dataclass
class YouTubeInfo:
    url: str
    title: str
    artist: Optional[str]
    duration: Optional[int]

    @staticmethod
    def from_url(url: str) -> "YouTubeInfo":
        ydl_opts = {
            'quiet': True,
            'skip_download': True,
            'extract_flat': False,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
        title = info.get('title')
        # Try artist from metadata or parse from title
        artist = info.get('artist') or info.get('uploader')
        # Common pattern "Artist - Song (Official...)": split on " - "
        if artist is None and title and ' - ' in title:
            artist = title.split(' - ', 1)[0]
        duration = info.get('duration')
        return YouTubeInfo(url=url, title=title or url, artist=artist, duration=duration)


@dataclass
class StreamInfo:
    url: str
    http_headers: Dict[str, str]


def get_best_audio_stream(youtube_url: str) -> Optional[StreamInfo]:
    """Return a direct audio URL and headers for VLC playback using yt-dlp.

    This extracts the best available audio-only stream. Some URLs may be short-lived
    but are suitable for immediate playback. Headers (e.g., User-Agent) are included
    to improve compatibility with the host CDN.
    """
    ydl_opts = {
        'quiet': True,
        'skip_download': True,
        'format': 'bestaudio/best',
        'noplaylist': True,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(youtube_url, download=False)

        # If a specific format was selected, yt-dlp typically exposes either
        # 'url' or 'requested_formats'. Prefer the explicit audio url when present.
        stream_url: Optional[str] = None
        if isinstance(info, dict):
            if 'url' in info and isinstance(info['url'], str):
                stream_url = info['url']
            elif 'requested_formats' in info and info['requested_formats']:
                # Usually the audio-only format is the last entry when bestaudio/best is used
                rf = info['requested_formats'][-1]
                stream_url = rf.get('url') if isinstance(rf, dict) else None
            elif 'formats' in info and info['formats']:
                # Fallback: pick the best audio-only format from formats
                audio_formats = [f for f in info['formats'] if f.get('acodec') != 'none']
                if audio_formats:
                    # Choose the highest abr
                    audio_formats.sort(key=lambda f: f.get('abr') or 0, reverse=True)
                    stream_url = audio_formats[0].get('url')

            headers = info.get('http_headers', {}) if isinstance(info, dict) else {}
            if stream_url:
                return StreamInfo(url=stream_url, http_headers=headers)
    except Exception:
        return None
    return None
