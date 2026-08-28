#!/usr/bin/env python3
import asyncio
import re
from pathlib import Path

from rich.text import Text
from textual import work
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Center, Horizontal, Middle, Vertical
from textual.widgets import Button, Footer, Input, Label, Log, ProgressBar, Static

from ytgrab_core import (
    QUALITY,
    ToolNotFound,
    downloads_dir,
    is_youtube,
    open_path,
    read_clipboard,
    run_download,
    video_url,
)

QUAL_IDS = {"q-1080p": "1080p", "q-720p": "720p", "q-480p": "480p"}
PROGRESS_RE = re.compile(r"\[download\]\s+([0-9.]+)%")
AVATAR = Path(__file__).resolve().with_name("mochiiwuff.png")
CREDIT = "dev by mochiiwuff"
BG = (18, 18, 18)


def avatar_pixels(w, h):
    max_w = max(28, (w or 80) - 4)
    max_rows = max(12, (h or 24) - 5)
    n = min(max_w, max_rows * 2, 72)
    n = max(36, n)
    return n if n % 2 == 0 else n - 1


def render_avatar(path, pixels):
    from PIL import Image, ImageDraw, ImageFilter

    im = Image.open(path).convert("RGBA")
    im = im.resize((pixels * 2, pixels * 2), Image.Resampling.LANCZOS)
    im = im.resize((pixels, pixels), Image.Resampling.LANCZOS)
    im = im.filter(ImageFilter.SHARPEN)
    mask = Image.new("L", (pixels, pixels), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, pixels - 1, pixels - 1), fill=255)
    canvas = Image.new("RGBA", (pixels, pixels), (*BG, 255))
    canvas.paste(im, (0, 0), mask)

    art = Text()
    rows = pixels // 2
    for y in range(rows):
        for x in range(pixels):
            top = canvas.getpixel((x, y * 2))[:3]
            bot = canvas.getpixel((x, y * 2 + 1))[:3]
            art.append("▀", style=f"rgb({top[0]},{top[1]},{top[2]}) on rgb({bot[0]},{bot[1]},{bot[2]})")
        if y != rows - 1:
            art.append("\n")
    return art, pixels, rows


class YtGrabApp(App):
    TITLE = "ytgrab"
    ENABLE_COMMAND_PALETTE = False
    CSS = """
    Screen { background: #121212; color: #d6d6d6; padding: 1 3; }
    Screen.splash-mode { padding: 0; }
    .hidden { display: none; }
    .splash-mode Footer { display: none; }
    #body { height: 1fr; }
    #splash-center { width: 100%; height: 1fr; }
    #splash-card { height: auto; align: center middle; }
    #avatar { overflow: hidden; text-wrap: nowrap; margin-bottom: 1; }
    #credit {
        height: 1;
        color: #e64d4d;
        text-style: italic;
        text-align: center;
        content-align: center middle;
    }
    #brand { color: #e64d4d; text-style: bold; margin-bottom: 1; }
    #prompt { color: #d6d6d6; text-style: bold; margin-bottom: 1; }
    #error, #file { height: 1; margin-top: 1; }
    #error { color: #e64d4d; }
    #file { color: #a8c5a0; }
    #url {
        width: 100%;
        color: #d6d6d6;
        background: #1a1a1a;
        border: tall #2b2b2b;
        padding: 0 1;
    }
    #url:focus { border: tall #e64d4d; }
    Button {
        border: none;
        min-width: 18;
        margin-right: 1;
        margin-top: 1;
        color: #d6d6d6;
        background: #1a1a1a;
    }
    Button:hover, Button:focus { background: #2b2b2b; color: #ffffff; }
    Button.primary { background: #8b2626; color: #f2f2f2; text-style: bold; }
    Button.primary:hover, Button.primary:focus { background: #e64d4d; color: #121212; }
    Button.ghost { background: #1a1a1a; color: #d6d6d6; }
    Button.choice {
        width: 64;
        height: 3;
        margin: 0 0 1 0;
        color: #d6d6d6;
        background: #1a1a1a;
        border: tall #2b2b2b;
        text-align: left;
        content-align: left middle;
        padding: 0 2;
    }
    Button.choice:hover, Button.choice:focus {
        color: #ffffff;
        background: #8b2626;
        border: tall #e64d4d;
        text-style: bold;
    }
    #actions { height: auto; }
    #choices { height: auto; width: auto; }
    #log {
        height: 1fr;
        min-height: 8;
        margin-top: 1;
        background: #1a1a1a;
        color: #bdbdbd;
        border: tall #2b2b2b;
    }
    ProgressBar { margin-top: 1; width: 64; color: #e64d4d; }
    Footer { background: #121212; color: #8a8a8a; dock: bottom; }
    """

    BINDINGS = [
        Binding("escape", "back", "back", show=True),
        Binding("ctrl+v", "paste", "paste", show=False),
        Binding("q", "quit", "quit", show=False),
    ]

    def __init__(self):
        super().__init__()
        self.theme = "textual-dark"
        self.step = "splash"
        self.url = ""
        self.fmt = "mp3"
        self.quality = "1080p"
        self.proc_holder = {"proc": None}
        self.saved_path = None
        self.busy = False
        self._skip = asyncio.Event()

    def compose(self) -> ComposeResult:
        yield Label("ytgrab", id="brand", classes="hidden")
        yield Vertical(id="body")
        yield Footer()

    async def on_mount(self):
        self.theme = "textual-dark"
        self.add_class("splash-mode")
        self.screen.add_class("splash-mode")
        self.run_worker(self.show_splash, exclusive=True, name="splash")

    def body(self):
        return self.query_one("#body", Vertical)

    async def reset_body(self):
        box = self.body()
        await box.remove_children()
        return box

    async def wait_skip(self, seconds):
        try:
            await asyncio.wait_for(self._skip.wait(), timeout=seconds)
            return True
        except TimeoutError:
            return False

    async def show_splash(self):
        self.step = "splash"
        self._skip = asyncio.Event()
        self.add_class("splash-mode")
        self.screen.add_class("splash-mode")
        self.query_one("#brand").add_class("hidden")
        box = await self.reset_body()

        if AVATAR.is_file():
            art, w, h = render_avatar(AVATAR, avatar_pixels(self.size.width, self.size.height))
        else:
            art, w, h = Text("mochiiwuff"), 16, 1

        avatar = Static(art, id="avatar", markup=False)
        credit = Label("", id="credit")
        card = Vertical(avatar, credit, id="splash-card")
        await box.mount(Center(Middle(card), id="splash-center"))
        avatar.styles.width = w
        avatar.styles.height = h
        avatar.styles.min_width = w
        avatar.styles.min_height = h
        credit.styles.width = w
        card.styles.width = w
        card.styles.min_width = w

        avatar.styles.opacity = 0.0
        avatar.styles.animate("opacity", value=1.0, duration=0.45)
        if await self.wait_skip(0.4):
            await self.finish_splash()
            return

        credit = self.query_one("#credit", Label)
        for i in range(len(CREDIT) + 1):
            if self._skip.is_set():
                break
            credit.update(CREDIT[:i])
            if await self.wait_skip(0.045):
                break
        if not self._skip.is_set():
            credit.update(CREDIT)
            await self.wait_skip(0.9)
        await self.finish_splash()

    async def finish_splash(self):
        if self.step == "splash":
            await self.show_url()

    async def on_key(self, event):
        if self.step == "splash" and event.key in {"enter", "space"}:
            self._skip.set()
            event.stop()

    async def on_click(self, event):
        if self.step == "splash":
            self._skip.set()
            event.stop()

    async def show_url(self):
        self.step = "url"
        self.remove_class("splash-mode")
        self.screen.remove_class("splash-mode")
        self.query_one("#brand").remove_class("hidden")
        box = await self.reset_body()
        clip = read_clipboard()
        prefill = video_url(clip) if is_youtube(clip) else ""
        await box.mount(
            Label("url", id="prompt"),
            Input(value=prefill, placeholder="https://youtu.be/...", id="url"),
            Horizontal(
                Button("paste", id="paste", classes="ghost"),
                Button("go", id="continue", classes="primary"),
                id="actions",
            ),
            Label("", id="error"),
        )
        self.set_focus(self.query_one("#url", Input))

    async def show_format(self):
        self.step = "format"
        box = await self.reset_body()
        await box.mount(
            Label("format", id="prompt"),
            Vertical(
                Button("mp3", id="mp3", classes="choice"),
                Button("mp4", id="mp4", classes="choice"),
                id="choices",
            ),
        )
        self.set_focus(self.query_one("#mp3", Button))

    async def show_quality(self):
        self.step = "quality"
        box = await self.reset_body()
        await box.mount(
            Label("quality", id="prompt"),
            Vertical(
                Button("1080p", id="q-1080p", classes="choice"),
                Button("720p", id="q-720p", classes="choice"),
                Button("480p", id="q-480p", classes="choice"),
                id="choices",
            ),
        )
        self.set_focus(self.query_one("#q-1080p", Button))

    async def show_download(self):
        self.step = "download"
        self.busy = True
        self.saved_path = None
        kind = "mp3" if self.fmt == "mp3" else f"mp4 {self.quality}"
        box = await self.reset_body()
        await box.mount(
            Label(kind, id="prompt"),
            ProgressBar(total=100, show_eta=False, id="progress"),
            Label("", id="file"),
            Log(id="log"),
            Horizontal(
                Button("folder", id="open", classes="ghost", disabled=True),
                Button("new", id="again", classes="ghost", disabled=True),
                Button("quit", id="quit", classes="ghost"),
                id="actions",
            ),
        )
        self.query_one("#progress", ProgressBar).update(progress=0)
        self.start_download()

    async def action_back(self):
        if self.step == "splash":
            self._skip.set()
            return
        if self.busy:
            self.stop_process()
            self.busy = False
        if self.step == "url":
            self.exit()
        elif self.step == "format":
            await self.show_url()
        elif self.step == "quality":
            await self.show_format()
        else:
            await self.show_url()

    def action_paste(self):
        if self.step != "url":
            return
        clip = read_clipboard()
        if not clip:
            self.query_one("#error", Label).update("clipboard empty")
            return
        field = self.query_one("#url", Input)
        field.value = clip.strip()
        self.query_one("#error", Label).update("")
        self.set_focus(field)

    async def on_input_submitted(self, event: Input.Submitted):
        if event.input.id == "url":
            await self.go_url()

    async def on_button_pressed(self, event: Button.Pressed):
        bid = event.button.id
        if bid == "paste":
            self.action_paste()
        elif bid == "continue":
            await self.go_url()
        elif bid == "open":
            open_path(self.saved_path.parent if self.saved_path else downloads_dir())
        elif bid == "again":
            await self.show_url()
        elif bid == "quit":
            self.exit()
        elif bid in {"mp3", "mp4"}:
            self.fmt = bid
            if self.fmt == "mp3":
                await self.show_download()
            else:
                await self.show_quality()
        elif bid in QUAL_IDS:
            self.quality = QUAL_IDS[bid]
            await self.show_download()

    async def go_url(self):
        raw = self.query_one("#url", Input).value.strip()
        err = self.query_one("#error", Label)
        if not raw or not is_youtube(raw):
            err.update("need a youtube url")
            return
        err.update("")
        self.url = video_url(raw)
        await self.show_format()

    def stop_process(self):
        proc = self.proc_holder.get("proc")
        if proc is not None:
            proc.kill()
            self.proc_holder["proc"] = None

    def handle_line(self, line):
        if not line or self.step != "download":
            return
        m = PROGRESS_RE.search(line)
        if m:
            self.query_one("#progress", ProgressBar).update(progress=min(float(m.group(1)), 100.0))
            return
        if "Destination:" in line:
            dest = Path(line.split("Destination:", 1)[1].strip())
            if dest.suffix.lower() in {".mp3", ".mp4"}:
                self.saved_path = dest
            self.query_one("#file", Label).update(dest.name)
        if "[ExtractAudio]" in line:
            self.query_one("#prompt", Label).update("converting")
        try:
            self.query_one("#log", Log).write_line(line)
        except Exception:
            pass

    def download_finished(self, code):
        self.busy = False
        if self.step != "download":
            return
        self.query_one("#open", Button).disabled = False
        self.query_one("#again", Button).disabled = False
        if code == 0:
            self.query_one("#progress", ProgressBar).update(progress=100)
            self.query_one("#prompt", Label).update("done")
            if self.saved_path is None:
                self.query_one("#file", Label).update(str(downloads_dir()))
        else:
            self.query_one("#prompt", Label).update("failed")

    @work(thread=True, exclusive=True)
    def start_download(self):
        height = None if self.fmt == "mp3" else QUALITY[self.quality]

        def on_line(line):
            self.call_from_thread(self.handle_line, line)

        try:
            code = run_download(
                self.url, self.fmt, height,
                stream=True, on_line=on_line, on_status=on_line,
                proc_holder=self.proc_holder,
            )
        except ToolNotFound as e:
            self.call_from_thread(self.handle_line, str(e))
            code = 1
        self.call_from_thread(self.download_finished, code)

    def on_unmount(self):
        self.stop_process()


def run_tui():
    YtGrabApp().run()
