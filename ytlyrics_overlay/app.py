import sys
from typing import Optional
from .overlay import LyricsOverlay
from .yt_extractor import YouTubeInfo
from .lyrics import LyricsProvider
from .player import AudioPlayer

from PyQt5.QtWidgets import QApplication


def run_app(url: Optional[str], genius_token: Optional[str], opacity: float, font_size: int, play_audio: bool) -> None:
    app = QApplication(sys.argv)

    lyrics_provider = LyricsProvider(genius_token=genius_token)
    player = AudioPlayer() if play_audio else None
    overlay = LyricsOverlay(opacity=opacity, font_point_size=font_size)

    if url:
        yt = YouTubeInfo.from_url(url)
        # Try to fetch synced lyrics (LRC) first
        lrc = lyrics_provider.fetch_lrc(title=yt.title, artist=yt.artist, duration_seconds=yt.duration)
        if lrc is not None:
            overlay.load_lrc(lrc)
        else:
            # Fallback to plain lyrics
            text = lyrics_provider.fetch_plain_lyrics(title=yt.title, artist=yt.artist)
            overlay.load_plain_text(text or "No lyrics found")

        if player:
            player.play_url_audio(url)
            overlay.bind_time_source(player.get_position_seconds)

    overlay.show()
    sys.exit(app.exec_())
