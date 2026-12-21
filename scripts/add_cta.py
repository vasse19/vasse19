"""Call to action at the end of a finished Short (his rule since 2026-12-21: « pour chaque short, à la fin de la vidéo, faut
mettre un call to action »). Over the last seconds a card slides up and fades in: red « ABONNE-TOI ! » button,
« LIKE · COMMENTE · PARTAGE », and his Instagram badge @monsieurvass19, with a sparkle. The video length is unchanged.
usage: add_cta.py IN.mp4 OUT.mp4 [--y Y] [--dur SECONDS] [--no-insta]
  --y: centre of the card in the 1080x1920 frame (default 1380; use ~330 on band layouts where the bottom is taken)
  --no-insta: leave out the Instagram badge (when the video already shows it)."""
import sys, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
args = sys.argv[1:]
def opt(name, default):
    if name in args: i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
    return default
Y = int(opt("--y", 1380)); DUR = float(opt("--dur", 3.2))
INSTA = "--no-insta" not in args; args = [a for a in args if a != "--no-insta"]
IN, OUT = args[:2]
FONTS = os.path.expanduser("~/.fonts")

def card():
    big = ImageFont.truetype(f"{FONTS}/anton-latin-400.ttf", 118)
    small = ImageFont.truetype(f"{FONTS}/poppins-latin-900.ttf", 50)
    W = 920; btn_txt = "ABONNE-TOI !"; bw = int(big.getlength(btn_txt)) + 110; bh = 170
    badge = Image.open(f"{REPO}/assets/icons/instagram-monsieurvass19.png") if INSTA else None
    if badge: badge = badge.resize((620, int(badge.height * 620 / badge.width)), Image.LANCZOS)
    H = 40 + bh + 30 + 70 + (20 + badge.height if badge else 0) + 40
    img = Image.new("RGBA", (W + 60, H + 60))
    shadow = Image.new("RGBA", img.size); ImageDraw.Draw(shadow).rounded_rectangle([30, 30, 30 + W, 30 + H], 46, fill=(0, 0, 0, 170))
    img = Image.alpha_composite(img, shadow.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(img); d.rounded_rectangle([30, 30, 30 + W, 30 + H], 46, fill=(10, 10, 14, 200))
    x0 = 30 + (W - bw) // 2; y0 = 30 + 40
    d.rounded_rectangle([x0, y0 + 8, x0 + bw, y0 + bh + 8], bh // 2, fill=(150, 0, 0, 255))          # 3D lip
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], bh // 2, fill=(235, 20, 30, 255))
    d.text((30 + W // 2, y0 + bh // 2 + 4), btn_txt, font=big, fill="white", anchor="mm")
    y = y0 + bh + 30 + 35
    d.text((30 + W // 2, y), "LIKE · COMMENTE · PARTAGE", font=small, fill=(255, 229, 0), anchor="mm", stroke_width=3, stroke_fill="black")
    if badge: img.alpha_composite(badge, (30 + (W - badge.width) // 2, y + 35 + 20))
    return img

png = os.path.join(tempfile.mkdtemp(), "cta.png"); card().save(png)
D = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", IN]))
T0 = max(D - DUR, 0)
fc = (f"[1:v]format=rgba,fade=in:st={T0:.3f}:d=0.3:alpha=1[c];"
      f"[0:v][c]overlay=x=(W-w)/2:y='{Y}-h/2+70*max(0\\,1-(t-{T0:.3f})/0.3)':enable='gte(t,{T0:.3f})',format=yuv420p[v];"
      f"[2:a]adelay={int(T0 * 1000)}|{int(T0 * 1000)},volume=0.5[s];"
      f"[0:a]aresample=48000[a0];[a0][s]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89:level=false,"
      f"aformat=sample_fmts=s16:channel_layouts=stereo[a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", IN, "-loop", "1", "-t", f"{D:.3f}", "-i", png,
                "-i", os.path.join(REPO, "assets/sfx/sparkle.mp3"), "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-cutoff", "18000",
                "-ar", "48000", "-movflags", "+faststart", OUT], check=True)
print("done", OUT, f"CTA from {T0:.1f}s")
