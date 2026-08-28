#!/bin/sh
set -e
root=$(CDPATH= cd -- "$(dirname "$0")" && pwd)
python3 -m pip install -r "$root/requirements.txt"
mkdir -p "$HOME/.local/bin"
ln -sf "$root/ytgrab.sh" "$HOME/.local/bin/ytgrab"
chmod +x "$root/ytgrab.sh" "$root/install.sh"
echo "done. if ytgrab is not found, add ~/.local/bin to PATH"
echo "you also need yt-dlp and ffmpeg"
echo "then run: ytgrab"
