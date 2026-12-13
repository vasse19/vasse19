"""TikTok cover for « Quavo & Offset à Abidjan » (1080x1920): the two rappers cut from the posters he sent, side by side with
a glow, 3D title, the dates, his logo top left.  usage: miniature_quavo_offset.py WORK OUT.jpg"""
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kali_fx import W, H, YEL, WHT, GOLD, paste, neon, rgba_file, glow_rgba, bg, block

WORK, OUT = sys.argv[1:3]
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ORANGE = (255, 140, 30)
q = cv2.imread(f"{WORK}/quavo.jpg").astype(np.float32) / 255; o = cv2.imread(f"{WORK}/offset.jpg").astype(np.float32) / 255
img = bg("black", 0.0) * 0.6
glow = np.zeros((H, W, 3), np.float32)                       # warm orange halo on the left, cool blue on the right
yy, xx = np.mgrid[0:H, 0:W]
glow += np.exp(-(((xx - 270) / 420) ** 2 + ((yy - 1050) / 620) ** 2))[..., None] * np.array([0.1, 0.45, 1.0], np.float32) * 0.55
glow += np.exp(-(((xx - 810) / 420) ** 2 + ((yy - 1050) / 620) ** 2))[..., None] * np.array([1.0, 0.45, 0.15], np.float32) * 0.45
img = np.clip(img + glow, 0, 1)
def panel(im, box, h, cx, cy, rot, col):
    x0, y0, x1, y1 = box; f = im[y0:y1, x0:x1]; s = h / f.shape[0]
    f = cv2.resize(f, None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4); f = np.clip(cv2.addWeighted(f, 1.4, cv2.GaussianBlur(f, (0, 0), 2), -0.4, 0), 0, 1)
    rgba = np.dstack([f[..., ::-1], np.ones(f.shape[:2], np.float32)])
    pad = 60; rgba = cv2.copyMakeBorder(rgba, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
    rgba = glow_rgba(rgba, col, 22, 1.0)
    M = cv2.getRotationMatrix2D((rgba.shape[1] / 2, rgba.shape[0] / 2), rot, 1.0)
    rgba = cv2.warpAffine(rgba, M, (rgba.shape[1], rgba.shape[0])); paste(img, rgba, cx, cy, 1.0)
panel(q, (118, 45, 312, 318), 720, 300, 1070, 4, ORANGE)        # Quavo (Mother Africa poster)
panel(o, (500, 70, 1000, 1075), 820, 815, 1060, -4, (120, 190, 255))   # Offset (Soluna Village poster)
paste(img, block("QUAVO & OFFSET", "À ABIDJAN", 1040, 560), W / 2, 330, 1.0)
d1, _ = neon("27-28 DÉC.  ·  29 DÉC.", 92, YEL); paste(img, d1, W / 2, 1600, 1.0)
d2, _ = neon("UNE OCCASION POUR LE RAP IVOIRE ?", 64, GOLD); paste(img, d2, W / 2, 1730, 1.0)
paste(img, rgba_file(os.path.join(REPO, "showreel/assets/logos/monsieur-vass.png"), 220), 140, 135, 1.0)
cv2.imwrite(OUT, (np.clip(img, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94]); print("done", OUT)
