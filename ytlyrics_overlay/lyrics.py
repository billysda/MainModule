from __future__ import annotations
from dataclasses import dataclass
from typing import List, Optional, Callable
import requests
import os

try:
    import lyricsgenius  # type: ignore
except Exception:  # pragma: no cover
    lyricsgenius = None


@dataclass
class LrcLine:
    time_seconds: float
    text: str


class LyricsProvider:
    def __init__(self, genius_token: Optional[str] = None) -> None:
        self.genius_token = genius_token or os.environ.get('GENIUS_TOKEN')

    def fetch_lrc(self, title: str, artist: Optional[str], duration_seconds: Optional[int]) -> Optional[List[LrcLine]]:
        # Try LRCLIB: https://lrclib.net/api/search
        query_artist = artist or ""
        try:
            resp = requests.get(
                "https://lrclib.net/api/search",
                params={"track_name": title, "artist_name": query_artist},
                timeout=10,
            )
            if resp.ok:
                results = resp.json()
                if results:
                    # Prefer entries closer in duration when available
                    if duration_seconds:
                        results = sorted(
                            results,
                            key=lambda r: abs((r.get("duration") or duration_seconds) - duration_seconds)
                        )
                    entry = results[0]
                    synced = entry.get("syncedLyrics") or entry.get("lrc") or ""
                    if synced:
                        return parse_lrc(synced)
        except Exception:
            pass
        return None

    def fetch_plain_lyrics(self, title: str, artist: Optional[str]) -> Optional[str]:
        # Try LRCLIB plain lyrics first
        try:
            resp = requests.get(
                "https://lrclib.net/api/search",
                params={"track_name": title, "artist_name": artist or ""},
                timeout=10,
            )
            if resp.ok:
                results = resp.json()
                if results:
                    entry = results[0]
                    plain = entry.get("plainLyrics")
                    if plain:
                        return plain
        except Exception:
            pass

        # Fallback to Genius if token available
        if self.genius_token and lyricsgenius is not None:
            try:
                g = lyricsgenius.Genius(self.genius_token, timeout=10, skip_non_songs=True)
                artist_name = artist or ""
                song = g.search_song(title, artist=artist_name)
                if song and song.lyrics:
                    return song.lyrics
            except Exception:
                return None
        return None


def parse_lrc(lrc_text: str) -> List[LrcLine]:
    lines: List[LrcLine] = []
    for raw in lrc_text.splitlines():
        raw = raw.strip()
        if not raw:
            continue
        # Format: [mm:ss.xx] text (can have multiple timestamps)
        i = 0
        timestamps: List[float] = []
        while i < len(raw) and raw[i] == '[':
            j = raw.find(']', i)
            if j == -1:
                break
            ts = raw[i + 1:j]
            try:
                minutes, rest = ts.split(':', 1)
                seconds = float(rest)
                tsec = int(minutes) * 60 + seconds
                timestamps.append(tsec)
            except Exception:
                pass
            i = j + 1
        text = raw[i:].strip()
        for t in timestamps:
            lines.append(LrcLine(time_seconds=t, text=text))
    lines.sort(key=lambda x: x.time_seconds)
    return lines
