"""Checks which videos in a YouTube playlist have captions."""

import csv
import sys

from collections import Counter
from typing import Dict, List, Tuple

from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError

REPORT_FILE = "playlist_caption_report.csv"
COULD_NOT_CHECK = "couldn't check"


def classify_captions(video_info: Dict) -> Tuple[str, bool, bool]:
    subtitles = video_info.get("subtitles") or {}
    auto_subtitles = video_info.get("automatic_captions") or {}

    has_manual = bool(subtitles)
    has_auto = bool(auto_subtitles)

    if has_manual:
        status = "manual captions"
    elif has_auto:
        status = "auto captions"
    else:
        status = "no captions"

    return status, has_manual, has_auto


def get_playlist_entries(playlist_url: str) -> List[Dict]:
    options = {
        "quiet": True,
        "extract_flat": True,
        "skip_download": True,
        "no_color": True,
    }

    with YoutubeDL(options) as ydl:
        playlist_info = ydl.extract_info(playlist_url, download=False)

    entries = playlist_info.get("entries") or []
    return [entry for entry in entries if entry]


def get_video_info(video_url: str) -> Dict:
    options = {
        "quiet": True,
        "skip_download": True,
        "no_color": True,
    }

    with YoutubeDL(options) as ydl:
        return ydl.extract_info(video_url, download=False)


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit('Add the playlist\'s link in quotes, such as "https://www.youtube.com/playlist?list=..."')
    playlist_url = sys.argv[1]

    print(f"Reading playlist: {playlist_url}")
    try:
        entries = get_playlist_entries(playlist_url)
    except DownloadError as exc:
        sys.exit(f"Couldn't read the playlist: {exc}")
    if not entries:
        sys.exit("No videos found. Check that the link is right and the playlist isn't private.")
    print(f"Found {len(entries)} videos in playlist. Checking caption availability...")

    rows = []
    for index, entry in enumerate(entries, start=1):
        video_id = entry.get("id")
        if not video_id:
            continue

        title = entry.get("title") or f"Video {index}"
        url = f"https://www.youtube.com/watch?v={video_id}"

        try:
            info = get_video_info(url)
            status, has_manual, has_auto = classify_captions(info)
            error = ""
        except Exception as exc:
            status, has_manual, has_auto = COULD_NOT_CHECK, False, False
            error = str(exc)

        rows.append(
            {
                "index": index,
                "title": title,
                "url": url,
                "status": status,
                "manual_captions": has_manual,
                "auto_captions": has_auto,
                "error": error,
            }
        )
        print(f"[{index}/{len(entries)}] {status} - {title}")

    with open(REPORT_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "index",
                "title",
                "url",
                "status",
                "manual_captions",
                "auto_captions",
                "error",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)

    counts = Counter(row["status"] for row in rows)

    print("\nSummary")
    print(f"With captions (manual or auto): {counts['manual captions'] + counts['auto captions']}")
    print(f"No captions: {counts['no captions']}")
    print(f"Couldn't check: {counts[COULD_NOT_CHECK]}")
    print(f"Saved CSV report to: {REPORT_FILE}")


if __name__ == "__main__":
    main()
