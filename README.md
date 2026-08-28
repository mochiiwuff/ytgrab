<p align="center">
  <img src="assets/logo.png" width="168" alt="ytgrab">
</p>

<h1 align="center">ytgrab</h1>

<p align="center">
  youtube → mp3 / mp4
  <br>
  <sub><i>dev by mochiiwuff</i></sub>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.10+-e64d4d?style=flat-square&labelColor=121212" alt="python">
  <img src="https://img.shields.io/badge/windows-cmd-e64d4d?style=flat-square&labelColor=121212" alt="windows">
  <img src="https://img.shields.io/badge/yt--dlp-+_ffmpeg-e64d4d?style=flat-square&labelColor=121212" alt="yt-dlp">
</p>

<p align="center">
  <img src="assets/demo.gif" width="720" alt="ytgrab demo">
</p>

click through the menu, or just run it from the shell. files land in your Downloads folder.

## install

needs [python](https://www.python.org/), [yt-dlp](https://github.com/yt-dlp/yt-dlp) and [ffmpeg](https://ffmpeg.org/).

```bash
pip install -r requirements.txt
```

windows: copy `ytgrab.cmd` somewhere on your PATH, or run `py ytgrab.py`.

## usage

```bash
ytgrab
```

```bash
ytgrab "https://youtu.be/xxxx" mp3
ytgrab "https://www.youtube.com/watch?v=xxxx" mp4 1080p
```

quality is only for mp4: `1080p` / `720p` / `480p`.

esc goes back. click or enter to pick.
