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

menu with the mouse, or commands in the shell. files go to Downloads.

## windows

1. install [git](https://git-scm.com/download/win) and [python 3.10+](https://www.python.org/downloads/) (tick **Add python.exe to PATH**)
2. clone and install:

```bat
git clone https://github.com/mochiiwuff/ytgrab.git
cd ytgrab
install.cmd
```

3. **close that window**, open a new cmd, then:

```bat
ytgrab
```

`install.cmd` installs the python packages, yt-dlp, ffmpeg, and puts `ytgrab` on your PATH.

after that:

```bat
ytgrab
ytgrab "https://youtu.be/xxxx" mp3
ytgrab "https://www.youtube.com/watch?v=xxxx" mp4 1080p
```

## install with pip / pipx / uv

you need [yt-dlp](https://github.com/yt-dlp/yt-dlp) and [ffmpeg](https://ffmpeg.org/) on your PATH first.

**pip** (user install):

```bash
python -m pip install --user git+https://github.com/mochiiwuff/ytgrab.git
```

or from a local clone: `python -m pip install .`

**pipx**:

```bash
pipx install git+https://github.com/mochiiwuff/ytgrab.git
```

**uv**:

```bash
uv tool install git+https://github.com/mochiiwuff/ytgrab.git
```

or from a local clone: `uv tool install .`

all three put the `ytgrab` command on your PATH:

```bash
ytgrab
ytgrab "https://youtu.be/xxxx" mp3
ytgrab "https://www.youtube.com/watch?v=xxxx" mp4 1080p
```

## linux / mac

```bash
git clone https://github.com/mochiiwuff/ytgrab.git
cd ytgrab
chmod +x install.sh ytgrab.sh
./install.sh
```

install [yt-dlp](https://github.com/yt-dlp/yt-dlp) and [ffmpeg](https://ffmpeg.org/) yourself, then:

```bash
ytgrab
```

(`~/.local/bin` must be on your PATH)

## usage

```
ytgrab                         menu
ytgrab <url> mp3               audio
ytgrab <url> mp4 1080p         video (1080p / 720p / 480p)
```

esc = back. click or enter = select.
