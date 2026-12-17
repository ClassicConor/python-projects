# Python projects

Three programs I've written in Python. Each folder has its own README with how to run it.

| Project | What it does | Made with |
|---|---|---|
| [wordle](wordle) | Wordle, in a window or in the terminal | Tkinter |
| [subject-tracker-mysql](subject-tracker-mysql) | Keeps track of students, subjects and modules in a database | MySQL |
| [youtube-caption-checker](youtube-caption-checker) | Checks which videos in a YouTube playlist have captions | yt-dlp |

## Running them

`subject-tracker-mysql` needs Python 3.10 or later. The window version of `wordle` needs Tkinter, which some Python installs leave out.

If a project needs extra packages, install them in a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```
