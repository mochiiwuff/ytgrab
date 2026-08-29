#!/usr/bin/env python3
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

USAGE = """\
usage: ytgrab
       ytgrab <url> mp3
       ytgrab <url> mp4 <1080p|720p|480p>
"""

YOUTUBE_HOSTS = ("youtube.com", "youtu.be", "youtube-nocookie.com")

QUALITY = {
    "1080p": 1080,
    "1080": 1080,
    "720p": 720,
    "720": 720,
    "480p": 480,
    "480": 480,
    "420p": 480,
    "420": 480,
}

BROWSERS = ("edge", "chrome", "firefox")


class ToolNotFound(Exception):
    def __init__(self, name):
        super().__init__(f"{name} not found")
        self.name = name


def fail(msg, code=1):
    print(f"ytgrab: {msg}", file=sys.stderr)
    sys.exit(code)


def downloads_dir():
    path = Path.home() / "Downloads"
    path.mkdir(parents=True, exist_ok=True)
    return path


def find_tool(name):
    path = shutil.which(name)
    if not path:
        raise ToolNotFound(name)
    return path


def is_youtube(url):
    url = url.lower()
    return any(host in url for host in YOUTUBE_HOSTS)


def video_url(url):
    parsed = urlparse(url.strip())
    host = (parsed.netloc or "").lower().removeprefix("www.")
    path = parsed.path or ""
    vid = None

    if host.startswith("youtu.be"):
        vid = path.strip("/").split("/")[0] or None
    elif "youtube" in host:
        qs = parse_qs(parsed.query)
        if qs.get("v"):
            vid = qs["v"][0]
        else:
            parts = [p for p in path.split("/") if p]
            if len(parts) >= 2 and parts[0] in {"shorts", "embed", "live", "v"}:
                vid = parts[1]

    if not vid:
        return url.strip()
    return f"https://www.youtube.com/watch?v={vid}"


def js_runtime():
    for name in ("deno", "node", "bun"):
        if shutil.which(name):
            return ["--js-runtimes", name]
    return []


def build_cmd(yt_dlp, ffmpeg, url, fmt, height, out_dir, cookies=None):
    cmd = [
        yt_dlp,
        "--ffmpeg-location", ffmpeg,
        "--no-playlist",
        "--windows-filenames",
        "--no-mtime",
        "--add-metadata",
        "-o", str(out_dir / "%(title)s [%(id)s].%(ext)s"),
        "--newline",
        *js_runtime(),
    ]
    if cookies:
        cmd += ["--cookies-from-browser", cookies]
    if fmt == "mp3":
        cmd += ["-x", "--audio-format", "mp3", "--audio-quality", "0", "--embed-metadata"]
    else:
        spec = (
            f"bestvideo[height<={height}][ext=mp4]+bestaudio[ext=m4a]/"
            f"bestvideo[height<={height}]+bestaudio/"
            f"best[height<={height}]"
        )
        cmd += ["-f", spec, "--merge-output-format", "mp4"]
    cmd.append(url)
    return cmd


def update_ytdlp(yt_dlp, quiet=False):
    kw = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL} if quiet else {}
    subprocess.run([yt_dlp, "-U"], check=False, **kw)
    subprocess.run([yt_dlp, "--rm-cache-dir"], check=False, **kw)


def stream_proc(cmd, on_line, holder=None):
    kw = {
        "stdout": subprocess.PIPE,
        "stderr": subprocess.STDOUT,
        "text": True,
        "encoding": "utf-8",
        "errors": "replace",
        "bufsize": 1,
    }
    if sys.platform == "win32":
        kw["creationflags"] = subprocess.CREATE_NO_WINDOW
    proc = subprocess.Popen(cmd, **kw)
    if holder is not None:
        holder["proc"] = proc
    try:
        for line in proc.stdout:
            on_line(line.rstrip("\r\n"))
        return proc.wait()
    finally:
        if holder is not None and holder.get("proc") is proc:
            holder["proc"] = None


def _exec(cmd, stream, on_line, holder):
    if stream:
        return stream_proc(cmd, on_line or (lambda _l: None), holder)
    return subprocess.run(cmd).returncode


def run_download(url, fmt, height, stream=False, on_line=None, on_status=None, proc_holder=None):
    url = video_url(url)
    yt_dlp = find_tool("yt-dlp")
    ffmpeg = find_tool("ffmpeg")
    out = downloads_dir()

    def status(msg):
        if on_status:
            on_status(msg)
        elif not stream:
            print(msg)

    status(f"mp3 -> {out}" if fmt == "mp3" else f"mp4 {height}p -> {out}")

    cmd = build_cmd(yt_dlp, ffmpeg, url, fmt, height, out)
    code = _exec(cmd, stream, on_line, proc_holder)
    if code == 0:
        status(f"saved to {out}")
        return 0

    status("updating yt-dlp")
    update_ytdlp(yt_dlp, quiet=bool(on_status))
    code = _exec(build_cmd(yt_dlp, ffmpeg, url, fmt, height, out), stream, on_line, proc_holder)
    if code == 0:
        status(f"saved to {out}")
        return 0

    for browser in BROWSERS:
        status(f"cookies: {browser}")
        code = _exec(
            build_cmd(yt_dlp, ffmpeg, url, fmt, height, out, browser),
            stream, on_line, proc_holder,
        )
        if code == 0:
            status(f"saved to {out}")
            return 0
    return code


def read_clipboard():
    if sys.platform != "win32":
        return ""
    try:
        r = subprocess.run(
            ["powershell", "-NoProfile", "-STA", "-Command", "Get-Clipboard -Raw"],
            capture_output=True, text=True, timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return (r.stdout or "").strip()


def open_path(path):
    if sys.platform == "win32":
        import os
        os.startfile(path)
    else:
        subprocess.Popen(["xdg-open", str(path)])


def main_cli(argv):
    if not argv or argv[0] in {"-h", "--help", "/?"} or len(argv) < 2:
        print(USAGE, end="")
        sys.exit(0 if argv and argv[0] in {"-h", "--help", "/?"} else 1)

    url, fmt = argv[0].strip(), argv[1].strip().lower()
    extra = argv[2:]

    if not is_youtube(url):
        fail("need a youtube url")
    if fmt not in {"mp3", "mp4"}:
        fail("format: mp3 or mp4")

    height = None
    if fmt == "mp3":
        if extra:
            fail("mp3 takes no quality")
    else:
        if len(extra) != 1 or extra[0].lower() not in QUALITY:
            fail("quality: 1080p, 720p or 480p")
        height = QUALITY[extra[0].lower()]

    try:
        code = run_download(url, fmt, height)
    except ToolNotFound as e:
        fail(str(e))
    if code:
        fail(f"failed ({code})", code)
