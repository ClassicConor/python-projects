# YouTube caption checker

Goes through a YouTube playlist and checks which videos have captions. Each video gets one of four results:

- **manual captions**: captions that someone uploaded
- **auto captions**: only the ones YouTube creates automatically
- **no captions**: neither
- **couldn't check**: the video is private, blocked or for members only, for example

The results are saved in `playlist_caption_report.csv`, along with the reason for any video that couldn't be checked.

## Running it

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python youtube_caption_checker.py "https://www.youtube.com/playlist?list=..."
```

Each run replaces the last report.

If it stops working, run `pip install --upgrade yt-dlp` first. YouTube changes often, and older versions stop being able to read it.
