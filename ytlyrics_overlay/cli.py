import argparse
from .app import run_app

def main():
    parser = argparse.ArgumentParser(description="YouTube Lyrics Overlay - paste a YouTube URL to display synced lyrics overlay")
    parser.add_argument("url", nargs="?", help="YouTube video URL")
    parser.add_argument("--genius-token", dest="genius_token", default=None, help="Genius API token (optional)")
    parser.add_argument("--opacity", type=float, default=0.7, help="Overlay window opacity (0.1-1.0)")
    parser.add_argument("--font-size", type=int, default=24, help="Lyrics font size")
    parser.add_argument("--no-audio", action="store_true", help="Skip audio playback (overlay only)")
    args = parser.parse_args()

    run_app(url=args.url, genius_token=args.genius_token, opacity=args.opacity, font_size=args.font_size, play_audio=not args.no_audio)
