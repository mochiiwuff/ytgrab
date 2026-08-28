"""Build README GIF + GitHub social banner to match the ytgrab TUI."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
AVATAR = ROOT / "mochiiwuff.png"

BG = (18, 18, 18, 255)
RED = (230, 77, 77, 255)
RED_DK = (139, 38, 38, 255)
FG = (214, 214, 214, 255)
WHITE = (255, 255, 255, 255)
MUTED = (138, 138, 138, 255)
PANEL = (26, 26, 26, 255)
BORDER = (43, 43, 43, 255)
GREEN = (168, 197, 160, 255)
TITLE = (30, 30, 30, 255)
OUTER = (12, 12, 12, 255)
INK = (18, 18, 18, 255)

W, H = 960, 560
BAR = 36
PAD_X, PAD_Y = 36, 22
URL = "https://youtu.be/BaW_jenozKc"
FILE = "youtube-dl test video.mp3"


def font(size, *, bold=False, italic=False):
    if italic:
        path = r"C:\Windows\Fonts\segoeuii.ttf"
    elif bold:
        path = r"C:\Windows\Fonts\consolab.ttf"
    else:
        path = r"C:\Windows\Fonts\CascadiaMono.ttf"
        if not Path(path).exists():
            path = r"C:\Windows\Fonts\consola.ttf"
    return ImageFont.truetype(path, size)


def rr(draw, box, r, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def mosaic(pixels=52, cw=8, ch=16):
    src = Image.open(AVATAR).convert("RGBA")
    src = src.resize((pixels * 2, pixels * 2), Image.Resampling.LANCZOS)
    src = src.resize((pixels, pixels), Image.Resampling.LANCZOS)
    src = src.filter(ImageFilter.SHARPEN)
    mask = Image.new("L", (pixels, pixels), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, pixels - 1, pixels - 1), fill=255)
    canvas = Image.new("RGBA", (pixels, pixels), (*BG[:3], 255))
    canvas.paste(src, (0, 0), mask)

    rows = pixels // 2
    im = Image.new("RGBA", (pixels * cw, rows * ch), BG)
    d = ImageDraw.Draw(im)
    for y in range(rows):
        for x in range(pixels):
            top = canvas.getpixel((x, y * 2))[:3]
            bot = canvas.getpixel((x, y * 2 + 1))[:3]
            x0, y0 = x * cw, y * ch
            d.rectangle((x0, y0, x0 + cw - 1, y0 + ch // 2 - 1), fill=top)
            d.rectangle((x0, y0 + ch // 2, x0 + cw - 1, y0 + ch - 1), fill=bot)
    return im


def chrome(content: Image.Image, *, splash=False) -> Image.Image:
    im = Image.new("RGBA", (W, H), OUTER)
    d = ImageDraw.Draw(im)
    rr(d, (0, 0, W - 1, H - 1), 14, fill=BG)
    d.rectangle((0, 2, W - 1, BAR), fill=TITLE)
    d.rectangle((0, 0, W - 1, 3), fill=RED)
    d.line((0, BAR, W, BAR), fill=BORDER)

    d.text((16, 10), "ytgrab", font=font(15, bold=True), fill=FG)
    bx = W - 110
    d.line((bx + 10, 20, bx + 20, 20), fill=MUTED, width=2)
    d.rectangle((bx + 46, 13, bx + 57, 24), outline=MUTED, width=1)
    d.line((bx + 82, 13, bx + 93, 24), fill=RED, width=2)
    d.line((bx + 93, 13, bx + 82, 24), fill=RED, width=2)

    inner = Image.new("RGBA", (W, H - BAR), BG)
    inner.paste(content, (0, 0), content)
    im.paste(inner, (0, BAR), inner)

    if not splash:
        fd = ImageDraw.Draw(im)
        fd.text((PAD_X, H - 28), "esc", font=font(13, bold=True), fill=MUTED)
        fd.text((PAD_X + 36, H - 28), "back", font=font(13), fill=MUTED)

    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, W - 1, H - 1), 14, fill=255)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    return out


def body() -> Image.Image:
    return Image.new("RGBA", (W, H - BAR), BG)


def brand(d, y=PAD_Y):
    d.text((PAD_X, y), "ytgrab", font=font(22, bold=True), fill=RED)
    return y + 40


def choice(d, xy, label, selected=False, w=620, h=52):
    x, y = xy
    fill = RED_DK if selected else PANEL
    outline = RED if selected else BORDER
    color = WHITE if selected else FG
    rr(d, (x, y, x + w, y + h), 6, fill=fill, outline=outline, width=2)
    d.text((x + 22, y + 14), label, font=font(20, bold=True), fill=color)
    return y + h + 10


def ghost(d, xy, label, primary=False, enabled=True):
    x, y = xy
    w, h = 108, 36
    if not enabled:
        fill, color, outline = PANEL, MUTED, BORDER
    elif primary:
        fill, color, outline = RED_DK, WHITE, RED
    else:
        fill, color, outline = PANEL, FG, BORDER
    rr(d, (x, y, x + w, y + h), 5, fill=fill, outline=outline, width=1)
    tw = d.textlength(label, font=font(15, bold=primary))
    d.text((x + (w - tw) / 2, y + 8), label, font=font(15, bold=primary), fill=color)
    return x + w + 12


def pointer(im: Image.Image, xy, click=False) -> Image.Image:
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x, y = xy
    s = 0.88 if click else 1.0
    pts = [
        (x, y),
        (x, y + 20 * s),
        (x + 6 * s, y + 15 * s),
        (x + 10 * s, y + 24 * s),
        (x + 13 * s, y + 23 * s),
        (x + 9 * s, y + 13 * s),
        (x + 17 * s, y + 13 * s),
    ]
    d.polygon(pts, fill=INK, outline=RED)
    return Image.alpha_composite(im, layer)


def screen_splash(credit: str) -> Image.Image:
    im = body()
    art = mosaic()
    x = (W - art.size[0]) // 2
    y = 28
    im.paste(art, (x, y), art)
    d = ImageDraw.Draw(im)
    tw = d.textlength(credit, font=font(18, italic=True)) if credit else 0
    d.text(((W - tw) / 2, y + art.size[1] + 18), credit, font=font(18, italic=True), fill=RED)
    return chrome(im, splash=True)


def screen_url(text: str, cursor=True) -> Image.Image:
    im = body()
    d = ImageDraw.Draw(im)
    y = brand(d)
    d.text((PAD_X, y), "url", font=font(18, bold=True), fill=FG)
    y += 36
    box = (PAD_X, y, W - PAD_X, y + 44)
    rr(d, box, 4, fill=PANEL, outline=RED, width=2)
    d.text((PAD_X + 14, y + 10), text, font=font(16), fill=FG)
    if cursor:
        tw = d.textlength(text, font=font(16))
        cx = PAD_X + 14 + tw + 1
        d.rectangle((cx, y + 10, cx + 10, y + 32), fill=RED)
    y += 60
    x = PAD_X
    x = ghost(d, (x, y), "paste")
    ghost(d, (x, y), "go", primary=True)
    return chrome(im)


def screen_format(selected="mp3") -> Image.Image:
    im = body()
    d = ImageDraw.Draw(im)
    y = brand(d)
    d.text((PAD_X, y), "format", font=font(18, bold=True), fill=FG)
    y += 40
    y = choice(d, (PAD_X, y), "mp3", selected == "mp3")
    choice(d, (PAD_X, y), "mp4", selected == "mp4")
    return chrome(im)


def screen_download(pct: int, done=False) -> Image.Image:
    im = body()
    d = ImageDraw.Draw(im)
    y = brand(d)
    d.text((PAD_X, y), "done" if done else "mp3", font=font(18, bold=True), fill=FG)
    y += 40
    bar_w, bar_h = 620, 14
    rr(d, (PAD_X, y, PAD_X + bar_w, y + bar_h), 4, fill=BORDER)
    fill_w = int(bar_w * pct / 100)
    if fill_w:
        rr(d, (PAD_X, y, PAD_X + fill_w, y + bar_h), 4, fill=RED)
    d.text((PAD_X + bar_w + 14, y - 2), f"{pct}%", font=font(16, bold=True), fill=FG)
    y += 28
    d.text((PAD_X, y), FILE if pct >= 50 or done else "", font=font(15), fill=GREEN)
    y += 36
    log = (PAD_X, y, W - PAD_X, H - BAR - 92)
    rr(d, log, 4, fill=PANEL, outline=BORDER, width=1)
    lines = []
    if pct >= 18:
        lines.append("[download]   18.2% of  3.64MiB")
    if pct >= 61:
        lines.append("[download]   61.4% of  3.64MiB")
    if done:
        lines.append("[ExtractAudio] Destination: " + FILE)
    ly = y + 12
    for line in lines:
        d.text((PAD_X + 14, ly), line, font=font(14), fill=(189, 189, 189, 255))
        ly += 22
    by = H - BAR - 70
    x = PAD_X
    x = ghost(d, (x, by), "folder", enabled=done)
    x = ghost(d, (x, by), "new", enabled=done)
    ghost(d, (x, by), "quit")
    return chrome(im)


def circle_avatar(size: int) -> Image.Image:
    src = Image.open(AVATAR).convert("RGBA")
    src = src.resize((size, size), Image.Resampling.LANCZOS)
    src = src.filter(ImageFilter.SHARPEN)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse((1, 1, size - 2, size - 2), fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(src, (0, 0), mask)
    ring = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(ring).ellipse((1, 1, size - 2, size - 2), outline=(230, 77, 77, 120), width=3)
    return Image.alpha_composite(out, ring)


def save_gif(frames: list[tuple[Image.Image, int]], path: Path) -> None:
    rgb = [im.convert("RGB") for im, _ in frames]
    durations = [ms for _, ms in frames]
    w, h = rgb[0].size
    strip = Image.new("RGB", (w, h * len(rgb)))
    for i, im in enumerate(rgb):
        strip.paste(im, (0, i * h))
    pal = strip.quantize(colors=256, method=Image.Quantize.MAXCOVERAGE)
    out = [im.quantize(palette=pal, dither=Image.Dither.NONE) for im in rgb]
    out[0].save(
        path,
        save_all=True,
        append_images=out[1:],
        duration=durations,
        loop=0,
        optimize=True,
        disposal=2,
    )


def build_banner() -> Path:
    bw, bh = 1280, 640
    bg = Image.new("RGBA", (bw, bh), BG)
    glow = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    g.ellipse((-200, -120, 460, 460), fill=(230, 77, 77, 42))
    g.ellipse((860, 180, 1500, 860), fill=(139, 38, 38, 36))
    bg = Image.alpha_composite(bg, glow.filter(ImageFilter.GaussianBlur(52)))

    ui = screen_format("mp3")
    ui = pointer(ui, (118, 158))
    scale = 500 / ui.size[1]
    ui = ui.resize((int(ui.size[0] * scale), 500), Image.Resampling.LANCZOS)
    sx, sy = bw - ui.size[0] - 48, (bh - ui.size[1]) // 2
    shadow = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        (sx + 12, sy + 16, sx + ui.size[0] + 8, sy + ui.size[1] + 16),
        16,
        fill=(0, 0, 0, 130),
    )
    bg = Image.alpha_composite(bg, shadow.filter(ImageFilter.GaussianBlur(16)))
    bg.paste(ui, (sx, sy), ui)

    av = circle_avatar(176)
    bg.paste(av, (72, 96), av)
    d = ImageDraw.Draw(bg)
    d.text((72, 300), "ytgrab", font=ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 74), fill=RED)
    d.text((74, 392), "youtube  ->  mp3 / mp4", font=font(24), fill=FG)
    d.text((74, 444), "dev by mochiiwuff", font=font(22, italic=True), fill=RED)

    path = ASSETS / "banner.png"
    bg.convert("RGB").save(path, "PNG", optimize=True)
    return path


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    credit = "dev by mochiiwuff"
    frames = [
        (screen_splash(""), 280),
        (screen_splash("dev"), 220),
        (screen_splash("dev by "), 220),
        (screen_splash(credit), 900),
        (screen_url("", True), 400),
        (screen_url(URL[:12], True), 160),
        (screen_url(URL[:18], True), 160),
        (screen_url(URL[:24], True), 160),
        (screen_url(URL, True), 700),
            (pointer(screen_format("mp3"), (118, 158)), 1100),
        (screen_download(18), 650),
        (screen_download(61), 650),
        (screen_download(100, done=True), 1500),
    ]
    gif = ASSETS / "demo.gif"
    save_gif(frames, gif)
    banner = build_banner()
    print("gif", gif, gif.stat().st_size)
    print("banner", banner, banner.stat().st_size)


if __name__ == "__main__":
    main()
