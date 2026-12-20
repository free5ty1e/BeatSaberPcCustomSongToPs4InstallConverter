#!/usr/bin/env python3
"""
youtube_fetch.py — the YouTube audio-fetch job (M14: the LMFAO playlist flow).

Invoked by the web app's Beat Sage section (never by users directly):
    python3 webapp/youtube_fetch.py --job '<json spec>'

The spec (built by server.py from the user's form):
    {
      "url": "<the YouTube watch/shorts/youtu.be URL>",
      "title": "<the fetch label — used for the output filename>"
    }

Flow: validate the URL (the YouTube hosts only) → yt-dlp extracts the audio
(the best quality MP3 via ffmpeg) into webapp/beatsage_uploads/ → the last
line is "FETCHED <path>" so the UI can wire the file into the Beat Sage form.
ANY failure prints a clear message and exits non-zero — the UI shows the
console (the single-job doctrine: the cancel button kills the process group).

PERSONAL USE: the download is the user's own assertion — the web app surfaces
a disclosure (YouTube's terms apply to whatever you fetch). The tool only
extracts audio for personal play on the user's own console.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

WEBAPP = Path(__file__).resolve().parent
UPLOAD_DIR = WEBAPP / "beatsage_uploads"

# The YouTube URL families we accept (no arbitrary sites — the fetch is a
# YouTube-audio convenience, not a general downloader).
_ALLOWED_HOSTS = (
    "youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com",
    "youtu.be", "www.youtu.be",
)
_PATH_RE = re.compile(r"^/(watch|shorts/|embed/|[A-Za-z0-9_-]{6,})")
_TIMEOUT = 900  # 15 minutes — the job's cancel also kills the process group


def validate_url(url: str) -> str:
    """Return the cleaned URL, or raise ValueError for non-YouTube inputs."""
    url = (url or "").strip()
    if not url:
        raise ValueError("empty URL")
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    from urllib.parse import urlparse
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    if host not in _ALLOWED_HOSTS:
        raise ValueError(f"not a YouTube URL (host '{host}') — "
                         f"paste a youtube.com/watch, youtu.be or youtube.com/shorts link")
    if not _PATH_RE.match(parsed.path or "/"):
        raise ValueError(f"unsupported YouTube path '{parsed.path}' — "
                         f"paste a /watch, /shorts or youtu.be link")
    return url


def safe_stem(title: str, url: str) -> str:
    base = (title or "").strip() or "youtube_audio"
    stem = "".join(c for c in base if c.isalnum() or c in ".-_ ")[:80].strip()
    stem = stem.replace(" ", "_") or f"youtube_{int(time.time())}"
    return f"{int(time.time())}_{stem}"


def run_fetch(url: str, out_template: str) -> Path:
    """Run yt-dlp (the module form — PATH-independent): the best audio → MP3."""
    cmd = [
        sys.executable, "-m", "yt_dlp",
        "--no-playlist",              # a watch URL with &list= must fetch ONE audio
        "-x", "--audio-format", "mp3", "--audio-quality", "0",
        "--no-progress",
        "-o", out_template,
        "--socket-timeout", "30",
        "--retries", "3",
        url,
    ]
    print(f"[YTFETCH] running: yt-dlp (the best audio → MP3)")
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=_TIMEOUT)
    # yt-dlp's progress chatter goes to stderr; surface the tail for the console
    tail = [l for l in (proc.stdout + proc.stderr).splitlines() if l.strip()][-12:]
    for l in tail:
        print(f"[YTFETCH] {l[:180]}")
    if proc.returncode != 0:
        raise RuntimeError(f"yt-dlp failed (exit {proc.returncode}) — "
                           f"check the URL, the video's availability, and the network")
    produced = sorted(UPLOAD_DIR.glob(out_template.replace('.%(ext)s', '') + '*.mp3'),
                      key=lambda p: p.stat().st_mtime)
    if not produced:
        raise RuntimeError("yt-dlp reported success but no MP3 landed in beatsage_uploads/")
    return produced[-1]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", required=True, help="the JSON spec")
    args = ap.parse_args()
    spec = json.loads(args.job)

    try:
        url = validate_url(spec.get("url", ""))
    except ValueError as e:
        print(f"[YTFETCH] ERROR: {e}")
        return 2
    title = spec.get("title", "")
    print(f"[YTFETCH] fetching audio for '{title or url}' (personal use — "
          f"YouTube's terms apply to what you fetch)")

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    stem = safe_stem(title, url)
    template = str(UPLOAD_DIR / f"{stem}.%(ext)s")

    try:
        out = run_fetch(url, template)
    except subprocess.TimeoutExpired:
        print("[YTFETCH] ERROR: the fetch timed out (15 min) — try a shorter video")
        return 3
    except RuntimeError as e:
        print(f"[YTFETCH] ERROR: {e}")
        return 4
    except FileNotFoundError:
        print("[YTFETCH] ERROR: yt-dlp is not installed — "
              "pip install yt-dlp (the web app's requirements include it)")
        return 5

    size = out.stat().st_size
    if size < 100_000:
        print(f"[YTFETCH] ERROR: the fetched file is suspiciously small "
              f"({size} B) — the video may be unavailable or protected")
        out.unlink(missing_ok=True)
        return 6
    print(f"[YTFETCH] audio extracted: {out.name} ({size:,} B)")
    print(f"FETCHED {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
