# -*- coding: utf-8 -*-
"""Logo VisiPilot avec bonnet de Noël posé sur le coin, comme porté.

Usage : python admin/make_logo.py [chemin/vers/logo.png]
Sorties : logo-visipilot-noel.png, logo-visipilot-noel-transparent.png
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT = os.path.join(ROOT, "logo.png")
SOURCE = sys.argv[1] if len(sys.argv) > 1 else DEFAULT

base = Image.open(SOURCE).convert("RGBA")
w, h = base.size

# --- Bonnet dessiné dans un carré de référence 100x100 puis dimensionné au logo ---
S = 100
art = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(art)
# cône rouge incliné vers la droite
d.polygon([(14, 74), (56, 8), (90, 76)], fill=(218, 36, 40, 255))
# pli sombre pour le volume
d.polygon([(26, 72), (56, 20), (46, 74)], fill=(168, 18, 26, 255))
# bordure fourrure blanche, légèrement bombée
d.rounded_rectangle((5, 68, 95, 96), radius=14, fill=(255, 255, 255, 255), outline=(220, 222, 230, 255), width=2)
for cx in range(16, 90, 15):
    d.ellipse((cx - 9, 69, cx + 9, 87), fill=(255, 255, 255, 255))
# pompom
d.ellipse((48, 0, 78, 30), fill=(255, 255, 255, 255), outline=(218, 220, 228, 255), width=2)
d.ellipse((55, 6, 72, 23), fill=(250, 250, 252, 255))

size = int(max(36, w * 0.20))
art = art.resize((size, size), Image.Resampling.LANCZOS)
hat = art.rotate(12, resample=Image.Resampling.BICUBIC, expand=True)
hw, hh = hat.size

# posé sur le coin supérieur droit, la bordure chevauchant le logo
px = int(w * 0.74)
py = int(-h * 0.10)

# ombre douce
shadow = Image.new("RGBA", base.size, (0, 0, 0, 0))
alpha_blur = hat.getchannel("A").filter(ImageFilter.GaussianBlur(max(2, size // 30)))
dark = Image.new("RGBA", hat.size, (0, 0, 0, 110))
dark.putalpha(alpha_blur)
shadow.alpha_composite(dark, (px + 3, py + 5))

out = Image.alpha_composite(base, shadow)
out.alpha_composite(hat, (px, py))
out.convert("RGB").save(os.path.join(ROOT, "logo-visipilot-noel.png"), optimize=True)

# variante fond transparent (le bonnet reste opaque)
transparent = out.copy()
pixels = transparent.load()
for yy in range(h):
    for xx in range(w):
        r, g, b, a = pixels[xx, yy]
        if px <= xx < px + hw and py <= yy < py + hh:
            continue
        if min(r, g, b) > 246:
            pixels[xx, yy] = (r, g, b, 0)
        elif min(r, g, b) > 232:
            pixels[xx, yy] = (r, g, b, max(0, int((255 - min(r, g, b)) * 18)))
transparent.save(os.path.join(ROOT, "logo-visipilot-noel-transparent.png"), optimize=True)
print("LOGOS OK", SOURCE, w, h, "hat", hw, hh)
