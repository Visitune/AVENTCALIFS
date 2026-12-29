#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Génère la carte de vœux 2027 et une vidéo animée à partir des visuels VisiPilot.

Sorties :
  cartes/carte-bonne-annee-2027.png       (1080 x 1350)
  cartes/video-bonne-annee-2027.mp4       (1080 x 1920, 12 s, 30 fps)

Usage :
  python3 admin/make_carte_video.py
  python3 admin/make_carte_video.py --preview
"""

from __future__ import annotations

import argparse
import math
import random
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
CARTE = ROOT / "cartes"
FONTS = CARTE / "fonts"
ASSETS = CARTE / "assets"

BANNER = ASSETS / "banner-noel.png"
LOGO = ASSETS / "logo-visipilot-noel-transparent.png"

FONT_DISPLAY = FONTS / "PlayfairDisplay.ttf"
FONT_BODY = FONTS / "Roboto.ttf"
FONT_ITALIC = FONTS / "Roboto-Italic.ttf"

# Palette (reprise du site)
NAVY_DARK = (5, 16, 30)
NAVY = (9, 34, 55)
NAVY_LIGHT = (16, 58, 82)
CREAM = (255, 243, 207)
GOLD = (248, 178, 41)
RED = (212, 36, 38)
GREEN = (22, 91, 51)
MUTED = (217, 221, 230)
WHITE = (255, 255, 255)


# ---------------------------------------------------------------------------
# Polices et textures
# ---------------------------------------------------------------------------

def font(path: Path, size: int, weight: int = 400, italic: bool = False) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(path, size)
    try:
        axes = f.get_variation_axes()
        if axes:
            # Roboto : (weight, width) ; Playfair : (weight,)
            values = [weight] + [100] * (len(axes) - 1)
            if italic and len(axes) == 2:
                values[0] = weight
            f.set_variation_by_axes(values[: len(axes)])
    except Exception:
        pass
    return f


def vertical_gradient(w: int, h: int, stops: list[tuple[float, tuple[int, int, int]]]) -> Image.Image:
    """Dégradé vertical à partir de stops [(position 0..1, RGB)]."""
    if not stops:
        return Image.new("RGB", (w, h), (0, 0, 0))
    src = Image.new("RGB", (1, 256))
    d = ImageDraw.Draw(src)
    for y in range(256):
        t = y / 255
        # trouve le segment
        for i in range(len(stops) - 1):
            p0, c0 = stops[i]
            p1, c1 = stops[i + 1]
            if p0 <= t <= p1:
                k = 0 if p1 == p0 else (t - p0) / (p1 - p0)
                color = tuple(int(c0[j] + (c1[j] - c0[j]) * k) for j in range(3))
                break
        else:
            color = stops[-1][1]
        d.point((0, y), fill=color)
    return src.resize((w, h), Image.Resampling.BICUBIC)


def radial_glow(w: int, h: int, box: tuple[int, int, int, int], color: tuple[int, int, int], radius: int, alpha: int = 80) -> Image.Image:
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(box, fill=color + (alpha,))
    return layer.filter(ImageFilter.GaussianBlur(radius))


def rounded_mask(w: int, h: int, radius: int) -> Image.Image:
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    return mask


def paste_rounded(base: Image.Image, img: Image.Image, box: tuple[int, int, int, int], radius: int = 24, border: tuple | None = None, border_width: int = 2) -> None:
    """Colle une image arrondie avec ombre et bordure."""
    x, y, w, h = box
    pad = 28
    canvas = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    if border:
        shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow)
        sd.rounded_rectangle([pad, pad + 10, pad + w, pad + h + 10], radius=radius + 8, fill=(0, 0, 0, 170))
        shadow = shadow.filter(ImageFilter.GaussianBlur(22))
        canvas.alpha_composite(shadow)
    if border:
        # bordure légèrement extérieure
        frame = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        ImageDraw.Draw(frame).rounded_rectangle(
            [pad - border_width, pad - border_width, pad + w + border_width, pad + h + border_width],
            radius=radius + border_width,
            outline=border + (220,),
            width=border_width,
        )
        canvas.alpha_composite(frame)
    canvas.paste(img, (pad, pad), rounded_mask(w, h, radius))
    base.alpha_composite(canvas, (x - pad, y - pad))


# ---------------------------------------------------------------------------
# Texte
# ---------------------------------------------------------------------------

def text_mask(text: str, f: ImageFont.FreeTypeFont, pad: int = 28) -> tuple[Image.Image, tuple[int, int, int, int]]:
    probe = ImageDraw.Draw(Image.new("L", (10, 10)))
    x0, y0, x1, y1 = probe.textbbox((0, 0), text, font=f)
    w = x1 - x0 + pad * 2
    h = y1 - y0 + pad * 2
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).text((pad - x0, pad - y0), text, font=f, fill=255)
    return mask, (x0, y0, x1, y1)


def gradient_image(w: int, h: int, stops: list[tuple[float, tuple[int, int, int]]], horizontal: bool = False) -> Image.Image:
    if horizontal:
        g = vertical_gradient(h, w, stops)
        return g.transpose(Image.Transpose.ROTATE_90)
    return vertical_gradient(w, h, stops)


def text_block(
    text: str,
    f: ImageFont.FreeTypeFont,
    *,
    fill: tuple[int, int, int] | None = None,
    gradient: list[tuple[float, tuple[int, int, int]]] | None = None,
    gradient_horizontal: bool = False,
    shadow: tuple[int, int, int] | None = None,
    shadow_offset: tuple[int, int] = (0, 0),
    shadow_blur: int = 0,
    shadow_alpha: float = 1.0,
    pad: int = 30,
) -> Image.Image:
    mask, _ = text_mask(text, f, pad=pad)
    w, h = mask.size
    if gradient is not None:
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        layer.paste(gradient_image(w, h, gradient, gradient_horizontal), (0, 0), mask)
    else:
        layer = Image.new("RGBA", (w, h), (fill or WHITE) + (255,))
        layer.putalpha(mask)

    ox, oy = shadow_offset
    extra_x = abs(ox) + (shadow_blur * 2 if shadow else 0)
    extra_y = abs(oy) + (shadow_blur * 2 if shadow else 0)
    out = Image.new("RGBA", (w + extra_x * 2, h + extra_y * 2), (0, 0, 0, 0))
    if shadow:
        sh = mask.filter(ImageFilter.GaussianBlur(shadow_blur))
        if shadow_alpha < 1:
            sh = sh.point(lambda a: int(a * shadow_alpha))
        sh_rgba = Image.new("RGBA", sh.size, shadow + (0,))
        sh_rgba.putalpha(sh)
        out.alpha_composite(sh_rgba, (pad + ox, pad + oy))
    out.alpha_composite(layer, (pad, pad))
    return out


def paste_center(base: Image.Image, block: Image.Image, cx: float, cy: float) -> None:
    base.alpha_composite(block, (int(cx - block.width / 2), int(cy - block.height / 2)))


def wrap_text(text: str, f: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    d = ImageDraw.Draw(Image.new("L", (10, 10)))
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        test = (current + " " + word).strip()
        if d.textlength(test, font=f) <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_lines(
    base: Image.Image,
    lines: list[str],
    f: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
    cx: float,
    y_start: float,
    line_height: float,
) -> None:
    d = ImageDraw.Draw(base)
    for i, line in enumerate(lines):
        d.text((cx, y_start + i * line_height), line, font=f, fill=fill, anchor="mm")


# ---------------------------------------------------------------------------
# Décor
# ---------------------------------------------------------------------------

def make_background(w: int, h: int, seed: int = 7) -> tuple[Image.Image, list[dict]]:
    base = vertical_gradient(
        w,
        h,
        [
            (0.0, (3, 12, 24)),
            (0.35, (7, 27, 46)),
            (0.72, (10, 41, 64)),
            (1.0, (14, 55, 78)),
        ],
    ).convert("RGBA")

    base.alpha_composite(radial_glow(w, h, (int(w * 0.12), int(h * 0.02), int(w * 0.88), int(h * 0.42)), RED, int(min(w, h) * 0.34), 55))
    base.alpha_composite(radial_glow(w, h, (int(w * 0.05), int(h * 0.55), int(w * 0.55), int(h * 1.05)), GOLD, int(min(w, h) * 0.42), 38))
    base.alpha_composite(radial_glow(w, h, (int(w * 0.55), int(h * 0.45), int(w * 1.15), int(h * 1.15)), GREEN, int(min(w, h) * 0.45), 35))

    # Flocons et grandes bactéries de neige.
    rng = random.Random(seed)
    flakes: list[dict] = []
    for i in range(150):
        flakes.append(
            {
                "x": rng.uniform(-40, w + 40),
                "y": rng.uniform(-40, h + 40),
                "r": rng.choice([1.0, 1.4, 1.8, 2.2, 2.8, 3.4]),
                "speed": rng.uniform(8, 34),
                "sway": rng.uniform(0, math.tau),
                "sway_speed": rng.uniform(0.25, 0.9),
                "alpha": rng.randint(35, 165),
                "depth": rng.uniform(0.35, 1.0),
            }
        )
    # Quelques gros flocons floutis.
    bokeh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bokeh)
    for _ in range(18):
        bx, by = rng.uniform(0, w), rng.uniform(0, h)
        br = rng.uniform(24, 90)
        bd.ellipse([bx - br, by - br, bx + br, by + br], fill=(255, 255, 255, rng.randint(8, 24)))
    bokeh = bokeh.filter(ImageFilter.GaussianBlur(18))
    base.alpha_composite(bokeh)
    return base, flakes


def draw_flakes(base: Image.Image, flakes: list[dict], t: float, dt: float = 1.0) -> None:
    d = ImageDraw.Draw(base, "RGBA")
    for f in flakes:
        f["y"] += f["speed"] * dt
        f["x"] += math.sin(t * f["sway_speed"] + f["sway"]) * 6 * dt
        if f["y"] > base.height + 40:
            f["y"] = -40
            f["x"] = random.uniform(-40, base.width + 40)
        if f["x"] > base.width + 40:
            f["x"] = -40
        if f["x"] < -40:
            f["x"] = base.width + 40
        r = f["r"]
        a = int(f["alpha"] * (0.72 + 0.28 * math.sin(t * 1.7 + f["sway"])))
        d.ellipse([f["x"] - r, f["y"] - r, f["x"] + r, f["y"] + r], fill=(255, 255, 255, max(0, min(255, a))))


def make_confetti(count: int, origin: tuple[float, float], spread: float, life: float = 2.6, seed: int = 1) -> list[dict]:
    rng = random.Random(seed)
    pieces = []
    colors = [GOLD, RED, GREEN, CREAM, (103, 183, 255), (232, 53, 53)]
    for _ in range(count):
        a = rng.uniform(0, math.tau)
        sp = rng.uniform(spread * 0.35, spread)
        pieces.append(
            {
                "x": origin[0] + math.cos(a) * rng.uniform(0, 60),
                "y": origin[1] + math.sin(a) * rng.uniform(0, 40),
                "vx": math.cos(a) * sp,
                "vy": math.sin(a) * sp - rng.uniform(30, 120),
                "rot": rng.uniform(0, math.tau),
                "vr": rng.uniform(-4, 4),
                "w": rng.uniform(5, 13),
                "h": rng.uniform(3, 8),
                "color": rng.choice(colors),
                "life": life * rng.uniform(0.65, 1.15),
                "age": 0.0,
                "drag": rng.uniform(0.9, 1.12),
            }
        )
    return pieces


def draw_confetti(base: Image.Image, pieces: list[dict], dt: float) -> None:
    d = ImageDraw.Draw(base, "RGBA")
    alive = []
    for p in pieces:
        p["age"] += dt
        if p["age"] >= p["life"]:
            continue
        p["vx"] *= p["drag"]
        p["vy"] = p["vy"] * p["drag"] + 90 * dt
        p["x"] += p["vx"] * dt
        p["y"] += p["vy"] * dt
        p["rot"] += p["vr"] * dt
        if p["y"] > base.height + 30:
            continue
        a = max(0, 255 * (1 - p["age"] / p["life"]))
        c = p["color"] + (int(a),)
        col = Image.new("RGBA", (1, 1), c)
        # rectangle pivoté via un petit canvas
        size = int(max(p["w"], p["h"]) * 3)
        tile = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        td.rectangle([size // 2 - p["w"] / 2, size // 2 - p["h"] / 2, size // 2 + p["w"] / 2, size // 2 + p["h"] / 2], fill=c)
        tile = tile.rotate(math.degrees(p["rot"]), resample=Image.Resampling.BICUBIC)
        base.alpha_composite(tile, (int(p["x"] - size / 2), int(p["y"] - size / 2)))
        alive.append(p)
    pieces[:] = alive


# ---------------------------------------------------------------------------
# Éléments graphiques
# ---------------------------------------------------------------------------

def banner_block(width: int = 900, height: int = 300) -> Image.Image:
    img = Image.open(BANNER).convert("RGB").resize((width, height), Image.Resampling.LANCZOS)
    # Ombre + bordure dorée
    pad = 30
    canvas = Image.new("RGBA", (width + pad * 2, height + pad * 2), (0, 0, 0, 0))
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle([pad, pad + 12, pad + width, pad + height + 12], radius=30, fill=(0, 0, 0, 190))
    shadow = shadow.filter(ImageFilter.GaussianBlur(24))
    canvas.alpha_composite(shadow)
    frame = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(frame).rounded_rectangle(
        [pad - 3, pad - 3, pad + width + 3, pad + height + 3],
        radius=32,
        outline=GOLD + (230,),
        width=3,
    )
    canvas.alpha_composite(frame)
    canvas.paste(img, (pad, pad), rounded_mask(width, height, 24))
    return canvas


def logo_block(height: int = 82) -> Image.Image:
    logo = Image.open(LOGO).convert("RGBA")
    w = int(logo.width * height / logo.height)
    logo = logo.resize((w, height), Image.Resampling.LANCZOS)
    return logo


def divider(base: Image.Image, cx: float, y: float, width: int, color: tuple[int, int, int], alpha: int = 170) -> None:
    d = ImageDraw.Draw(base, "RGBA")
    d.line([(cx - width / 2, y), (cx - 26, y)], fill=color + (alpha,), width=2)
    d.line([(cx + 26, y), (cx + width / 2, y)], fill=color + (alpha,), width=2)
    d.polygon([(cx, y - 9), (cx + 9, y), (cx, y + 9), (cx - 9, y)], fill=GOLD + (alpha,))


# ---------------------------------------------------------------------------
# Carte statique
# ---------------------------------------------------------------------------

def make_card() -> Path:
    W, H = 1080, 1350
    base, flakes = make_background(W, H, seed=11)
    draw_flakes(base, flakes, 0.0)

    # Bannière
    banner = banner_block(900, 292)
    paste_center(base, banner, W / 2, 200)

    d = ImageDraw.Draw(base, "RGBA")

    # Titre
    f_title = font(FONT_DISPLAY, 86, weight=700)
    t1 = text_block("BONNE ANNÉE", f_title, fill=CREAM, shadow=(0, 0, 0), shadow_offset=(0, 8), shadow_blur=14, shadow_alpha=0.75)
    paste_center(base, t1, W / 2, 492)

    f_year = font(FONT_DISPLAY, 186, weight=700)
    t2 = text_block(
        "2027",
        f_year,
        gradient=[(0.0, CREAM), (0.42, GOLD), (0.78, (255, 214, 120)), (1.0, RED)],
        shadow=(0, 0, 0),
        shadow_offset=(0, 10),
        shadow_blur=18,
        shadow_alpha=0.8,
    )
    paste_center(base, t2, W / 2, 686)

    f_sub = font(FONT_BODY, 29, weight=700)
    d.text((W / 2, 806), "HAPPY NEW YEAR", font=f_sub, fill=MUTED + (240,), anchor="mm")

    # Filet séparateur
    divider(base, W / 2, 862, 520, GOLD, 180)

    # Voeux courts (sans labels de langue)
    f_w1 = font(FONT_BODY, 30, weight=800)
    d.text((W / 2, 940), "IA sur le terrain. Pas dans les slides.", font=f_w1, fill=GOLD + (245,), anchor="mm")
    f_w2 = font(FONT_BODY, 26, weight=700)
    d.text((W / 2, 1000), "AI on the ground. Not in slides.", font=f_w2, fill=(255, 255, 255) + (245,), anchor="mm")
    f_w3 = font(FONT_BODY, 26, weight=700)
    d.text((W / 2, 1060), "Performance · Food Safety · 2027", font=f_w3, fill=(235, 240, 246) + (240,), anchor="mm")

    # Pied de page
    d.line([(120, 1202), (W - 120, 1202)], fill=GOLD + (90,), width=2)
    logo = logo_block(70)
    paste_center(base, logo, W / 2, 1248)
    f_url = font(FONT_BODY, 25, weight=700)
    d.text((W / 2, 1304), "visipilot.com", font=f_url, fill=GOLD + (245,), anchor="mm")
    f_small = font(FONT_BODY, 17, weight=400)
    d.text((W / 2, 1338), "contact@visipilot.com  ·  Rennes, France", font=f_small, fill=MUTED + (210,), anchor="mm")

    # Bordure intérieure
    d = ImageDraw.Draw(base, "RGBA")
    d.rounded_rectangle([24, 24, W - 25, H - 25], radius=34, outline=GOLD + (70,), width=2)

    out = CARTE / "carte-bonne-annee-2027.png"
    base.convert("RGB").save(out, "PNG", optimize=True)
    print(f"Carte : {out} ({W}x{H})")
    return out


# ---------------------------------------------------------------------------
# Vidéo
# ---------------------------------------------------------------------------

def make_video(out_path: Path, seconds: float = 12.0, fps: int = 30, width: int = 1080, height: int = 1920, progress: bool = True) -> Path:
    total_frames = int(round(seconds * fps))
    base, flakes = make_background(width, height, seed=23)
    banner = banner_block(900, 300)
    logo = logo_block(120)

    f_title = font(FONT_DISPLAY, 88, weight=700)
    f_year = font(FONT_DISPLAY, 190, weight=700)
    f_sub = font(FONT_BODY, 31, weight=700)
    f_body = font(FONT_BODY, 28, weight=400)
    f_small = font(FONT_BODY, 22, weight=400)

    # Textes pré-rendus (leurs positions peuvent être animées)
    title1 = text_block("BONNE ANNÉE", f_title, fill=CREAM, shadow=(0, 0, 0), shadow_offset=(0, 8), shadow_blur=16, shadow_alpha=0.8)
    title2 = text_block(
        "2027",
        f_year,
        gradient=[(0.0, CREAM), (0.42, GOLD), (0.78, (255, 214, 120)), (1.0, RED)],
        shadow=(0, 0, 0),
        shadow_offset=(0, 10),
        shadow_blur=20,
        shadow_alpha=0.85,
    )
    subtitle = text_block("HAPPY NEW YEAR", f_sub, fill=MUTED, shadow=(0, 0, 0), shadow_offset=(0, 4), shadow_blur=10, shadow_alpha=0.6)

    wish_fr = text_block("IA sur le terrain. Pas dans les slides.", font(FONT_BODY, 36, weight=800), fill=GOLD)
    wish_en = text_block("AI on the ground. Not in slides.", font(FONT_BODY, 32, weight=700), fill=(255, 255, 255))
    wish_common = text_block("Performance · Food Safety · 2027", font(FONT_BODY, 34, weight=700), fill=(235, 240, 246))

    confetti_a = make_confetti(90, (width / 2, 900), 520, life=2.8, seed=101)
    confetti_b = make_confetti(120, (width / 2, 1500), 620, life=3.0, seed=202)

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg,
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{width}x{height}",
        "-r",
        str(fps),
        "-i",
        "-",
        "-an",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "20",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(out_path),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    def ease_out_back(x: float) -> float:
        x = max(0.0, min(1.0, x))
        c1 = 1.70158
        c3 = c1 + 1
        return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

    def clamp01(x: float) -> float:
        return max(0.0, min(1.0, x))

    def ease_out(x: float) -> float:
        x = clamp01(x)
        return 1 - (1 - x) ** 3

    def fade(t: float, start: float, end: float) -> float:
        if t <= start:
            return 0.0
        if t >= end:
            return 1.0
        return ease_out((t - start) / (end - start))

    def alpha_of(a: float) -> int:
        return int(max(0, min(1, a)) * 255)

    def paste_alpha(base: Image.Image, block: Image.Image, cx: float, cy: float, alpha: float) -> None:
        if alpha <= 0.001:
            return
        b = block.copy()
        if alpha < 1:
            r, g, bl, a = b.split()
            b = Image.merge("RGBA", (r, g, bl, a.point(lambda v: int(v * alpha))))
        base.alpha_composite(b, (int(cx - block.width / 2), int(cy - block.height / 2)))

    def paste_scaled(base: Image.Image, block: Image.Image, cx: float, cy: float, scale: float, alpha: float) -> None:
        if alpha <= 0.001 or scale <= 0.001:
            return
        if abs(scale - 1) < 0.001:
            paste_alpha(base, block, cx, cy, alpha)
            return
        nw, nh = max(1, int(block.width * scale)), max(1, int(block.height * scale))
        b = block.resize((nw, nh), Image.Resampling.LANCZOS)
        paste_alpha(base, b, cx, cy, alpha)

    try:
        for frame_idx in range(total_frames):
            t = frame_idx / fps
            dt = 1.0 / fps
            frame = base.copy()
            draw_flakes(frame, flakes, t, dt)
            draw_confetti(frame, confetti_a, dt)
            draw_confetti(frame, confetti_b, dt)

            # Petites étincelles autour du titre
            d = ImageDraw.Draw(frame, "RGBA")
            for i in range(18):
                ang = i * math.tau / 18 + t * 0.6
                rad = 330 + math.sin(t * 2 + i) * 18
                sx = width / 2 + math.cos(ang) * rad
                sy = 850 + math.sin(ang) * rad * 0.55
                sr = 1.2 + 1.8 * abs(math.sin(t * 3 + i))
                d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=CREAM + (int(80 + 120 * abs(math.sin(t * 2.5 + i))),))

            # Bannière : arrive puis flotte
            ba = fade(t, 0.25, 1.8)
            by = 620 + (230 - 620) * ease_out(clamp01((t - 0.25) / 1.55))
            bscale = 1.0 + 0.035 * (1 - ease_out(clamp01((t - 0.25) / 1.55)))
            bfloat = math.sin(t * 1.15) * 5
            paste_scaled(frame, banner, width / 2, by + bfloat, bscale, ba)

            # Ligne d'en-tête
            # Titre principal
            s1 = 0.96 + 0.04 * ease_out(clamp01((t - 2.0) / 1.2))
            paste_scaled(frame, title1, width / 2, 700 + 18 * (1 - ease_out(clamp01((t - 2.0) / 1.2))), s1, fade(t, 1.9, 3.3))

            # Année avec scintillement
            year_alpha = fade(t, 2.55, 4.15)
            year_scale = 0.9 + 0.1 * ease_out(clamp01((t - 2.55) / 1.6))
            # Couche de scintillement : une bande blanche diagonale qui traverse
            shimmer = Image.new("RGBA", title2.size, (0, 0, 0, 0))
            sd = ImageDraw.Draw(shimmer)
            offset = ((t - 2.55) / 1.8) * title2.width * 1.6 - title2.width
            if -200 < offset < title2.width + 200:
                sd.polygon(
                    [
                        (offset, -100),
                        (offset + 180, -100),
                        (offset + 420, title2.height + 100),
                        (offset + 240, title2.height + 100),
                    ],
                    fill=(255, 255, 255, 70),
                )
                shimmer = shimmer.filter(ImageFilter.GaussianBlur(18))
            year_layer = Image.alpha_composite(title2, shimmer)
            paste_scaled(frame, year_layer, width / 2, 900 + 24 * (1 - ease_out(clamp01((t - 2.55) / 1.6))), year_scale, year_alpha)

            # Sous-titre
            paste_alpha(frame, subtitle, width / 2, 1065 - 16 * (1 - fade(t, 3.4, 4.8)), fade(t, 3.3, 4.9))

            # Filet
            d = ImageDraw.Draw(frame, "RGBA")
            dw = 520 * ease_out(clamp01((t - 4.4) / 1.1))
            if dw > 1:
                divider(frame, width / 2, 1120, int(dw), GOLD, 200)

            # Voeux IA (FR - or)
            paste_alpha(frame, wish_fr, width / 2, 1160, fade(t, 4.8, 6.0))

            # Voeux IA (EN - blanc)
            paste_alpha(frame, wish_en, width / 2, 1245, fade(t, 6.0, 7.2))

            # Ligne commune
            paste_alpha(frame, wish_common, width / 2, 1335, fade(t, 7.0, 8.4))

            # Logo et lien
            la = fade(t, 8.2, 9.6)
            paste_scaled(frame, logo, width / 2, 1740, 1.0 + 0.03 * math.sin(t * 2), la)
            url = text_block("visipilot.com", font(FONT_BODY, 46, weight=800), fill=GOLD, shadow=(0, 0, 0), shadow_offset=(0, 6), shadow_blur=14, shadow_alpha=0.9)
            paste_alpha(frame, url, width / 2, 1835, fade(t, 8.8, 10.0))
            link = text_block("contact@visipilot.com  ·  Rennes, France", font(FONT_BODY, 23, weight=400), fill=MUTED)
            paste_alpha(frame, link, width / 2, 1870, fade(t, 9.1, 10.3))

            # Bordure
            d = ImageDraw.Draw(frame, "RGBA")
            d.rounded_rectangle([26, 26, width - 27, height - 27], radius=38, outline=GOLD + (65,), width=2)

            proc.stdin.write(frame.convert("RGB").tobytes())
            if progress and (frame_idx % 30 == 0 or frame_idx == total_frames - 1):
                print(f"  image {frame_idx + 1}/{total_frames} ({t:5.2f}s)", flush=True)
    finally:
        proc.stdin.close()
        stderr = proc.stderr.read().decode("utf-8", "replace")
        code = proc.wait()
        if code != 0:
            raise RuntimeError(f"ffmpeg a échoué ({code}):\n{stderr}")

    print(f"Vidéo : {out_path} ({width}x{height}, {seconds}s, {fps} fps)")
    return out_path


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(description="Carte et vidéo de vœux 2027 VisiPilot")
    parser.add_argument("--preview", action="store_true", help="génère une version courte/plus légère pour test")
    parser.add_argument("--seconds", type=float, default=12.0)
    args = parser.parse_args()

    CARTE.mkdir(exist_ok=True)
    make_card()

    if args.preview:
        out = CARTE / "video-bonne-annee-2027-preview.mp4"
        make_video(out, seconds=3.0, fps=24, width=1080, height=1920)
    else:
        make_video(CARTE / "video-bonne-annee-2027.mp4", seconds=args.seconds)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())