"""Paper-collage style helpers (« style papier », after the editing demo Monsieur Vass sent on 2026-12-30): crumpled paper
backgrounds, torn paper strips, big keyword titles, B&W cutouts with a thick coloured sticker outline, red circles, tape,
rubber stamps, hand-drawn arrows, typewriter text and small boxed captions with the active word highlighted.
Everything is RGB float32 in [0,1] at 1080x1920; elements are RGBA float32 arrays (premultiplied = no)."""
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
F = lambda n: os.path.expanduser(f"~/.fonts/{n}")
ANTON, BEBAS, POP9, POP6 = F("anton-latin-400.ttf"), F("bebas-neue-latin-400.ttf"), F("poppins-latin-900.ttf"), F("poppins-latin-600.ttf")
TYPE, HAND = F("special-elite-latin-400.ttf"), F("caveat-latin-700.ttf")
ORANGE, LIME, RED, GOLD, CREAM, INK, WHITE = (255, 122, 28), (214, 240, 140), (226, 35, 40), (232, 182, 60), (240, 230, 208), (24, 22, 20), (250, 248, 242)
KRAFT, GREY, NAVY, PAPER = (198, 168, 128), (128, 128, 126), (38, 52, 78), (236, 228, 212)

def paper(col, seed, crumple=1.0, size=(W, H)):
    """Crumpled paper: base colour lit by a random height map + creases + fibre noise."""
    w, h = size; rng = np.random.default_rng(seed)
    hm = np.zeros((h // 4, w // 4), np.float32)
    for s, a in ((3, 0.15), (9, 0.8), (28, 2.4)):
        hm += cv2.GaussianBlur(rng.normal(0, 1, hm.shape).astype(np.float32), (0, 0), s) * a * s
    cr = np.zeros_like(hm)
    for _ in range(7):                                                     # folds: ridges along random lines
        p0 = rng.uniform(0, 1, 2) * (hm.shape[1], hm.shape[0]); ang = rng.uniform(0, np.pi)
        yy, xx = np.mgrid[:hm.shape[0], :hm.shape[1]].astype(np.float32)
        d = (xx - p0[0]) * np.sin(ang) - (yy - p0[1]) * np.cos(ang)
        cr += -np.abs(d).clip(0, 40) / 40 * rng.uniform(0.5, 1.2)
    hm = cv2.resize(hm / (hm.std() + 1e-6) + cr * 0.9, (w, h), interpolation=cv2.INTER_CUBIC)
    gy, gx = np.gradient(hm); sh = -(gx * 0.6 + gy * 0.8); sh = sh / (sh.std() + 1e-6)
    shade = 1 + 0.045 * crumple * sh
    fib = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 0.7) * 0.03
    vig = 1 - 0.18 * (((np.mgrid[:h, :w][1] - w / 2) / w) ** 2 + ((np.mgrid[:h, :w][0] - h / 2) / h) ** 2) * 2
    img = np.array(col, np.float32)[None, None] / 255 * (shade * vig)[..., None] + fib[..., None]
    return np.clip(img, 0, 1).astype(np.float32)

def pil_rgba(im): return np.asarray(im.convert("RGBA"), np.float32) / 255

def text_rgba(txt, font, size, fill, stroke=0, stroke_fill=None, track=0):
    f = ImageFont.truetype(font, size); pad = size // 3 + stroke
    if track:
        ws = [f.getbbox(c)[2] - f.getbbox(c)[0] if c != " " else size * 0.3 for c in txt]; tw = int(sum(ws) + track * len(txt))
    else:
        x0, y0, x1, y1 = f.getbbox(txt, stroke_width=stroke); tw = x1 - x0
    asc, desc = f.getmetrics()
    im = Image.new("RGBA", (tw + 2 * pad, asc + desc + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if track:
        x = pad
        for c, cw in zip(txt, ws):
            d.text((x, pad), c, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill); x += cw + track
    else:
        d.text((pad - f.getbbox(txt)[0], pad), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im.crop(im.getbbox())

def torn_mask(w, h, seed, edges="tb", amp=14):
    """Alpha mask of a paper piece with ragged (torn) edges on the given sides."""
    rng = np.random.default_rng(seed); m = Image.new("L", (w, h), 0)
    def rag(n): return np.cumsum(rng.normal(0, 1, n)) * 0.9 + rng.normal(0, amp * 0.25, n)
    xs = np.linspace(0, w, 70)
    t = rag(70); t = amp + (t - t.mean()).clip(-amp, amp) if "t" in edges else np.zeros(70)
    b = rag(70); b = h - amp + (b - b.mean()).clip(-amp, amp) if "b" in edges else np.full(70, h)
    pts = list(zip(xs, t)) + list(zip(xs[::-1], b[::-1]))
    ImageDraw.Draw(m).polygon([tuple(map(float, p)) for p in pts], fill=255)
    return m

def strip(txt, font, size, fg, bgcol, seed, pad=(50, 34), track=0):
    """Title on a torn paper strip, with a white torn fibre edge and a soft shadow."""
    t = text_rgba(txt, font, size, fg, track=track); w, h = t.width + 2 * pad[0], t.height + 2 * pad[1]
    tex = paper(bgcol, seed, 0.6, (w, h)); base = Image.fromarray((tex * 255).astype(np.uint8)).convert("RGBA")
    m = torn_mask(w, h, seed); fibre = torn_mask(w, h, seed + 1, amp=16)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0)); out.paste(Image.new("RGBA", (w, h), WHITE + (255,)), (0, 0), fibre)
    out.paste(base, (0, 0), m); out.alpha_composite(t, (pad[0], pad[1]))
    return shadow(out)

def shadow(im, off=(8, 12), blur=10, a=0.45):
    w, h = im.size; p = blur * 2
    out = Image.new("RGBA", (w + 2 * p, h + 2 * p), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    out.alpha_composite(sh, (p + off[0], p + off[1])); out = out.filter(ImageFilter.GaussianBlur(blur)); out.alpha_composite(im, (p, p))
    return out

def sticker(im, col, width=16, off=(-10, -8), bw=True, contrast=1.25):
    """Cutout -> B&W (optional) with a thick solid coloured outline offset behind it (the 'AFTER' look)."""
    a = np.asarray(im.getchannel("A")).copy()
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > 110).astype(np.uint8))
    if n > 2: keep = 1 + np.argmax(st[1:, 4]); a[lab != keep] = 0                # drop stray specks (they would get an outline)
    rgb = np.asarray(im.convert("RGB"), np.float32)
    if bw:
        g = rgb @ np.float32([0.3, 0.59, 0.11]); g = np.clip((g - 128) * contrast + 128, 0, 255); rgb = np.repeat(g[..., None], 3, 2)
    p = width + max(abs(off[0]), abs(off[1])) + 4; h, w = a.shape
    A = np.zeros((h + 2 * p, w + 2 * p), np.uint8); A[p:p + h, p:p + w] = a
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * width + 1, 2 * width + 1))
    ring = cv2.dilate((A > 110).astype(np.uint8) * 255, k); ring = np.roll(ring, off, (1, 0))
    out = np.zeros((h + 2 * p, w + 2 * p, 4), np.float32); out[..., :3] = np.float32(col) / 255; out[..., 3] = ring / 255
    fg = np.zeros_like(out); fg[p:p + h, p:p + w, :3] = rgb / 255; fg[p:p + h, p:p + w, 3] = a / 255
    al = fg[..., 3:4]; out[..., :3] = fg[..., :3] * al + out[..., :3] * (1 - al); out[..., 3] = np.maximum(out[..., 3], fg[..., 3])
    return Image.fromarray((out * 255).astype(np.uint8))

def circle(d, col, seed=0, rough=True):
    im = Image.new("RGBA", (d, d), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse((4, 4, d - 4, d - 4), fill=col + (255,))
    if rough:
        n = np.random.default_rng(seed).normal(0, 1, (d // 6, d // 6)).astype(np.float32)
        n = cv2.resize(cv2.GaussianBlur(n, (0, 0), 1), (d, d)); a = np.asarray(im.getchannel("A"), np.float32) * np.clip(0.88 + 0.1 * n, 0, 1)
        im.putalpha(Image.fromarray(a.astype(np.uint8)))
    return im

def tape(w=230, h=64, ang=-12, seed=0):
    im = Image.new("RGBA", (w, h), (238, 228, 196, 170)); m = torn_mask(w, h, seed, "tb", 4)
    t = Image.new("RGBA", (w, h), (0, 0, 0, 0)); t.paste(im, (0, 0), m)
    return t.rotate(ang, expand=True, resample=Image.BICUBIC)

def stamp(lines, col=RED, size=86, ang=-9, seed=3, fill=None):
    ts = [text_rgba(l, ANTON, size, col + (255,)) for l in lines]; w = max(t.width for t in ts) + 70; h = sum(t.height for t in ts) + 24 * len(ts) + 50
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, w - 6, h - 6), 14, outline=col + (255,), width=10, fill=fill + (235,) if fill else None); y = 30
    for t in ts: im.alpha_composite(t, ((w - t.width) // 2, y)); y += t.height + 24
    n = np.random.default_rng(seed).random((h, w)).astype(np.float32); n = cv2.GaussianBlur(n, (0, 0), 1.2)
    a = np.asarray(im.getchannel("A"), np.float32) * np.where(n > 0.42, 0.95, 0.35); im.putalpha(Image.fromarray(a.astype(np.uint8)))
    return im.rotate(ang, expand=True, resample=Image.BICUBIC)

def arrow(p0, p1, bend=0.3, col=WHITE, width=9):
    """Hand-drawn curved arrow from p0 to p1 (local coordinates of a W x H layer)."""
    p0, p1 = np.float32(p0), np.float32(p1); v = p1 - p0; n = np.float32([-v[1], v[0]]); c = (p0 + p1) / 2 + n * bend
    ts = np.linspace(0, 1, 40)[:, None]; pts = (1 - ts) ** 2 * p0 + 2 * (1 - ts) * ts * c + ts ** 2 * p1
    x0, y0 = pts.min(0) - 60; x1, y1 = pts.max(0) + 60; im = Image.new("RGBA", (int(x1 - x0), int(y1 - y0)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    q = [(float(x - x0), float(y - y0)) for x, y in pts]; d.line(q, fill=col + (255,), width=width, joint="curve")
    dv = pts[-1] - pts[-5]; dv /= np.linalg.norm(dv) + 1e-6
    for s in (1, -1):
        r = np.float32([[np.cos(s * 2.6), -np.sin(s * 2.6)], [np.sin(s * 2.6), np.cos(s * 2.6)]]) @ dv * 42
        d.line([q[-1], (q[-1][0] + float(r[0]), q[-1][1] + float(r[1]))], fill=col + (255,), width=width)
    return im, (float(x0), float(y0))

def torn_photo(path_or_im, width, seed, ang=0, border=18, torn="b"):
    im = path_or_im if isinstance(path_or_im, Image.Image) else Image.open(path_or_im).convert("RGB")
    im = im.resize((width, int(im.height * width / im.width)), Image.LANCZOS); w, h = im.width + 2 * border, im.height + 2 * border
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0)); fr = Image.new("RGBA", (w, h), WHITE + (255,)); fr.paste(im, (border, border))
    out.paste(fr, (0, 0), torn_mask(w, h, seed, torn, 12)); out = shadow(out, (10, 16), 14, 0.55)
    return out.rotate(ang, expand=True, resample=Image.BICUBIC)

def ticket(top, big, sub, col=CREAM, seed=5):
    w, h = 820, 300; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w, h), 26, fill=col + (255,))
    for y in (0, h): [d.ellipse((x - 22, y - 22, x + 22, y + 22), fill=(0, 0, 0, 0)) for x in (600,)]
    for y in range(20, h - 10, 26): d.line((600, y, 600, y + 12), fill=INK + (255,), width=4)
    for t, f, s, c, y in ((top, POP6, 34, (110, 100, 90), 34), (big, ANTON, 92, RED, 82), (sub, POP6, 34, INK, 214)):
        tt = text_rgba(t, f, s, c + (255,))
        if tt.width > 560: tt = tt.resize((560, int(tt.height * 560 / tt.width)), Image.LANCZOS)
        im.alpha_composite(tt, ((600 - tt.width) // 2, y))
    ad = text_rgba("2027", ANTON, 70, INK + (255,)).rotate(90, expand=True); im.alpha_composite(ad, (600 + (220 - ad.width) // 2, (h - ad.height) // 2))
    return shadow(im.rotate(-4, expand=True, resample=Image.BICUBIC))

def ease(k): k = min(max(k, 0.0), 1.0); return 1 - (1 - k) ** 3

def paste(dst, el, cx, cy, scale=1.0, alpha=1.0, rot=0.0):
    """Composite RGBA element (float32 array or PIL) centred at (cx, cy)."""
    if alpha <= 0.003 or scale <= 0.01: return
    a = el if isinstance(el, np.ndarray) else pil_rgba(el)
    if abs(scale - 1) > 1e-3 or abs(rot) > 1e-3:
        h, w = a.shape[:2]; M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, scale)
        c, s = abs(M[0, 0]), abs(M[0, 1]); nw, nh = int(h * s + w * c) + 2, int(h * c + w * s) + 2
        M[0, 2] += nw / 2 - w / 2; M[1, 2] += nh / 2 - h / 2
        a = cv2.warpAffine(a, M, (nw, nh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    h, w = a.shape[:2]; x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + w, dst.shape[1]), min(y0 + h, dst.shape[0])
    if xa >= xb or ya >= yb: return
    s = a[ya - y0:yb - y0, xa - x0:xb - x0]; al = s[..., 3:4] * alpha
    dst[ya:yb, xa:xb] = dst[ya:yb, xa:xb] * (1 - al) + s[..., :3] * al

def pop(k, d=0.2):
    """Scale for a pop-in: 0.6 -> 1.08 -> 1.0."""
    if k < 0: return 0
    if k < d * 0.6: return 0.6 + 0.48 * ease(k / (d * 0.6))
    return 1.08 - 0.08 * ease((k - d * 0.6) / (d * 0.4))

def caption(words, active, size=54):
    """Small white rounded box, words in grey, active word in ink (black)."""
    f = ImageFont.truetype(POP6, size); sp = size * 0.32
    ws = [f.getbbox(w)[2] - f.getbbox(w)[0] for w in words]; tw = int(sum(ws) + sp * (len(words) - 1))
    asc, desc = f.getmetrics(); pw, ph = 26, 12; im = Image.new("RGBA", (tw + 2 * pw, asc + desc + 2 * ph - 6), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 12, fill=(250, 250, 248, 240)); x = pw
    for i, (w, ww) in enumerate(zip(words, ws)):
        d.text((x - f.getbbox(w)[0], ph - 4), w, font=f, fill=INK + (255,) if i == active else (150, 150, 150, 255)); x += ww + sp
    return im
