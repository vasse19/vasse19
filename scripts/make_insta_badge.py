"""Draws his Instagram badge (gradient Instagram glyph + « @monsieurvass19 ») as a transparent PNG.
usage: make_insta_badge.py OUT.png [HANDLE]"""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; HANDLE = sys.argv[2] if len(sys.argv) > 2 else "@monsieurvass19"
S = 4; G = 120 * S                                        # glyph size, drawn 4x then downscaled for clean edges
y, x = np.mgrid[0:G, 0:G] / G
t = np.clip((x * 0.35 + (1 - y) * 0.65), 0, 1)[..., None]  # bottom-left yellow -> pink -> top-right purple
stops = np.array([[254, 218, 117], [250, 126, 30], [214, 41, 118], [150, 47, 191], [79, 91, 213]], float)
idx = t * (len(stops) - 1); i0 = np.floor(idx).astype(int).clip(0, len(stops) - 2); f = idx - i0
grad = stops[i0[..., 0]] * (1 - f) + stops[i0[..., 0] + 1] * f
glyph = Image.fromarray(grad.astype(np.uint8)).convert("RGBA")
mask = Image.new("L", (G, G), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, G - 1, G - 1], radius=int(G * 0.27), fill=255)
glyph.putalpha(mask); d = ImageDraw.Draw(glyph); lw = int(G * 0.075)
m = int(G * 0.2); d.rounded_rectangle([m, m, G - m, G - m], radius=int(G * 0.17), outline="white", width=lw)
r = int(G * 0.15); c = G // 2; d.ellipse([c - r, c - r, c + r, c + r], outline="white", width=lw)
dr = int(G * 0.045); dx, dy = int(G * 0.69), int(G * 0.31); d.ellipse([dx - dr, dy - dr, dx + dr, dy + dr], fill="white")
glyph = glyph.resize((G // S, G // S), Image.LANCZOS)
font = ImageFont.truetype(os.path.expanduser("~/.fonts/poppins-latin-900.ttf"), 64)
tw = int(font.getlength(HANDLE)); Wd, Hd = glyph.width + 24 + tw + 20, max(glyph.height, 90) + 20
img = Image.new("RGBA", (Wd, Hd)); ty = Hd // 2
txt = Image.new("RGBA", (Wd, Hd)); td = ImageDraw.Draw(txt)
td.text((glyph.width + 24, ty), HANDLE, font=font, fill=(0, 0, 0, 200), anchor="lm", stroke_width=8, stroke_fill=(0, 0, 0, 200))
img = Image.alpha_composite(img, txt.filter(ImageFilter.GaussianBlur(4)))
ImageDraw.Draw(img).text((glyph.width + 24, ty), HANDLE, font=font, fill="white", anchor="lm", stroke_width=3, stroke_fill="black")
img.alpha_composite(glyph, (6, (Hd - glyph.height) // 2))
img.save(OUT); print("done", OUT, img.size)
