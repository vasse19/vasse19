"""Versus thumbnail (1920x1080): two artist photos split by a red crack + two-word 3D title.
Usage: thumb_versus.py LEFT.jpg RIGHT.jpg OUT.jpg "WORD1" "WORD2"
Reuses the 3D text and brush stroke of thumb3d.py (his « MOTEUR COUPÉ » look)."""
import sys, re, numpy as np, cv2
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

left, right, out, w1, w2 = sys.argv[1:6]
OW, OH = 1920, 1080
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf"
rng = np.random.default_rng(7)
src = (Path(__file__).parent / "thumb3d.py").read_text()
exec(src[src.index("# ---------- brush stroke"):src.index('top = text3d(')])

def side(path, fx, fy, w, out_w):
    """Crop around the face centre (fx, fy as 0-1), fill out_w x OH, grade dark/red."""
    im = cv2.imread(path); h0, w0 = im.shape[:2]
    cw = int(w0 * w); ch = int(cw * OH / out_w)
    if ch > h0: ch = h0; cw = int(ch * out_w / OH)
    x0 = int(np.clip(fx * w0 - cw / 2, 0, w0 - cw)); y0 = int(np.clip(fy * h0 - ch * 0.38, 0, h0 - ch))
    c = im[y0:y0 + ch, x0:x0 + cw]
    if cw < out_w: c = cv2.detailEnhance(cv2.resize(c, (cw * 2, ch * 2), interpolation=cv2.INTER_CUBIC), 6, 0.08)
    c = cv2.resize(c, (out_w, OH), interpolation=cv2.INTER_LANCZOS4).astype(np.float32) / 255
    c = np.clip(c + 0.35 * (c - cv2.GaussianBlur(c, (0, 0), 2.0)), 0, 1)
    c = np.clip((c - 0.5) * 1.15 + 0.48, 0, 1)
    L = c.mean(axis=2, keepdims=True)
    c = c * 0.75 + (L ** 1.2) * np.array([0.12, 0.12, 0.75], np.float32) * 0.35   # red mood
    return c

H = OW // 2 + 120
A = side(left, 0.53, 0.16, 0.62, H)   # Booba
B = side(right, 0.55, 0.30, 1.0, H)   # Didi B
img = np.zeros((OH, OW, 3), np.float32)
# jagged crack line, slightly tilted
ys = np.linspace(0, OH, 14)
xs = OW / 2 + np.linspace(60, -60, 14) + rng.normal(0, 28, 14)
pts = np.stack([xs, ys], 1).astype(np.int32)
mask = np.zeros((OH, OW), np.uint8)
cv2.fillPoly(mask, [np.vstack([[[0, 0]], pts, [[0, OH]]])], 1)
m = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 1.2)[..., None]
img[:, :H] += A * m[:, :H]
img[:, OW - H:] += B * (1 - m[:, OW - H:])
# vignette
yy, xx = np.mgrid[0:OH, 0:OW].astype(np.float32)
img *= np.clip(1.3 - np.sqrt(((xx - OW / 2) / OW) ** 2 + ((yy - OH * 0.4) / OH) ** 2) * 1.1, 0.4, 1)[..., None]
# glowing crack
crack = np.zeros((OH, OW), np.float32)
cv2.polylines(crack, [pts], False, 1.0, 9, cv2.LINE_AA)
glow = cv2.GaussianBlur(crack, (0, 0), 22) * 2.2
core = cv2.GaussianBlur(crack, (0, 0), 1.5)
img = 1 - (1 - img) * (1 - np.clip(glow, 0, 1)[..., None] * np.array([0.05, 0.05, 1.0], np.float32))
img = np.clip(img + core[..., None] * np.array([0.75, 0.8, 1.0], np.float32), 0, 1)
photo = Image.fromarray(cv2.cvtColor((img * 255).astype(np.uint8), cv2.COLOR_BGR2RGB)).convert("RGBA")

top = text3d(w1, 230, "chrome"); bot = text3d(w2, 300, "red")
block = Image.new("RGBA", (max(top.width, bot.width) + 200, top.height + bot.height + 60))
br = brush(int(bot.width * 1.05), 220)
block.alpha_composite(br, (-10, top.height - 130 + int(bot.height * 0.6)))
block.alpha_composite(top, ((block.width - top.width) // 2 - 60, 20))
block.alpha_composite(bot, ((block.width - bot.width) // 2 - 100, top.height - 130))
block = block.rotate(5, expand=True, resample=Image.BICUBIC)
a = block.split()[3].filter(ImageFilter.GaussianBlur(28))
glowL = Image.new("RGBA", block.size, (255, 20, 20, 0)); glowL.putalpha(a.point(lambda v: int(v * 0.85)))
s = 860 / block.width
block = block.resize((int(block.width * s), int(block.height * s)), Image.LANCZOS); glowL = glowL.resize(block.size, Image.LANCZOS)
pos = ((OW - block.width) // 2, OH - block.height + 70)
photo.alpha_composite(glowL, pos); photo.alpha_composite(block, pos)
photo.convert("RGB").save(out, quality=94)
