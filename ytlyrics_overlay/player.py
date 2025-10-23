from __future__ import annotations
from typing import Optional, Callable, Dict
import vlc
from .yt_extractor import get_best_audio_stream


class AudioPlayer:
    def __init__(self) -> None:
        self.instance = vlc.Instance('--no-video')
        self.player = self.instance.media_player_new()

    def play_url_audio(self, url: str) -> None:
        # Prefer a direct audio stream via yt-dlp for smoother playback
        stream = get_best_audio_stream(url)
        if stream is not None:
            # Create media with custom HTTP headers if provided
            media = self.instance.media_new(stream.url)
            if stream.http_headers:
                # Convert headers dict into VLC option strings
                for key, value in stream.http_headers.items():
                    media.add_option(f"http-header={key}: {value}")
        else:
            media = self.instance.media_new(url)
        self.player.set_media(media)
        self.player.play()

    def pause(self) -> None:
        self.player.pause()

    def stop(self) -> None:
        self.player.stop()

    def get_position_seconds(self) -> float:
        time_ms = self.player.get_time()
        if time_ms < 0:
            return 0.0
        return time_ms / 1000.0
