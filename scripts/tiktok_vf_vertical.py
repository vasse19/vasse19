r"""French version of a vertical TikTok that already has English captions burned in: the video stays vertical as it is
(upscaled to 1080x1920), the English caption band is blurred out and the French subtitles are written in its place, his logo
top left (as on his Shorts), original sound (safety limiter only, optional gain).
usage: tiktok_vf_vertical.py VIDEO CUES.txt OUT.mp4 MASK [GAIN_DB] [--insta]
--insta: his Instagram badge @monsieurvass19 centred near the bottom (y 1780).
MASK: x:y:w:h of the English caption band in source pixels, or « none » (no captions to hide: French ones in the lower third),
      or several timed bands when the layout changes: « x:y:w:h@t0-t1;x:y:w:h@t0-t1 » (each French cue goes on the band
      active at its start).
CUES.txt: one cue per line, « start|end|A, B or C|text » — A white, B yellow, C light blue (same colours as the source captions);
          « start|end|T@y|text » covers an on-screen title card (white rounded box centred at output y, black text, \N for
          a line break) with its French version."""
import sys, os, subprocess

INSTA = "--insta" in sys.argv
ARGS = [a for a in sys.argv[1:] if a != "--insta"]
VIDEO, CUES, OUT, MASK = ARGS[:4]
GAIN = float(ARGS[4]) if len(ARGS) > 4 else 0.0
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
LOGO = os.path.join(REPO, "showreel/assets/logos/monsieur-vass.png")
W, H = 1080, 1920
vw, vh = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                           "-of", "csv=p=0", VIDEO]).decode().split(",")[:2])
k = W / vw
MASKS = []                                            # (x, y, w, h, t0, t1)
if MASK != "none":
    for m in MASK.split(";"):
        box, _, span = m.partition("@"); t0, t1 = map(float, span.split("-")) if span else (0, 1e9)
        MASKS.append((*map(int, box.split(":")), t0, t1))
def cy_at(t):                                         # French subtitles centred on the English line active at that time
    for mx, my, mw, mh, t0, t1 in MASKS:
        if t0 <= t < t1: return int((my + mh / 2) * k)
    return int((MASKS[0][1] + MASKS[0][3] / 2) * k) if MASKS else int(H * 0.80)

def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
ass = [f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: A,Poppins Black,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,7,3,8,50,50,0,1
Style: B,Poppins Black,78,&H0028F0FF,&H0028F0FF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,7,3,8,50,50,0,1
Style: C,Poppins Black,78,&H00FFB46E,&H00FFB46E,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,7,3,8,50,50,0,1
Style: T,Poppins Black,60,&H00000000,&H00000000,&H00FFFFFF,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,60,60,0,1
Style: TB,Poppins Black,44,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""]
for line in open(CUES, encoding="utf-8"):
    if not line.strip() or line.startswith("#"): continue
    s, e, who, txt = line.rstrip("\n").split("|", 3)
    if who.startswith("T@"):                          # title card: rounded white box, then the black text on it
        y = int(who[2:]); bw, bh, r = 940, 74 * (txt.count("\\N") + 1) + 52, 30; x0, y0 = (W - bw) // 2, y - bh // 2
        rect = (f"m {r} 0 l {bw - r} 0 b {bw} 0 {bw} 0 {bw} {r} l {bw} {bh - r} b {bw} {bh} {bw} {bh} {bw - r} {bh} "
                f"l {r} {bh} b 0 {bh} 0 {bh} 0 {bh - r} l 0 {r} b 0 0 0 0 {r} 0")
        ass.append(f"Dialogue: 2,{ts(float(s))},{ts(float(e))},TB,,0,0,0,,{{\\an7\\pos({x0},{y0})\\p1}}{rect}{{\\p0}}")
        ass.append(f"Dialogue: 3,{ts(float(s))},{ts(float(e))},T,,0,0,0,,{{\\an5\\pos({W // 2},{y})}}{txt}")
        continue
    pop = rf"{{\an5\pos({W // 2},{cy_at(float(s))})\fad(40,40)\fscx88\fscy88\t(0,90,\fscx100\fscy100)}}"
    ass.append(f"Dialogue: 0,{ts(float(s))},{ts(float(e))},{who},,0,0,0,,{pop}{txt}")
SUBS = os.path.splitext(OUT)[0] + ".ass"
open(SUBS, "w", encoding="utf-8").write("\n".join(ass) + "\n")

F = 18                                                # feathered edges so the blurred band does not read as a box
chain, last = [], "[0:v]"
for n, (mx, my, mw, mh, t0, t1) in enumerate(MASKS):
    chain.append(f"{last}split[a{n}][b{n}];[b{n}]crop={mw + 2 * F}:{mh + 2 * F}:{mx - F}:{my - F},boxblur=16:4,format=rgba,"
                 f"geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='255*clip(min(min(X,W-1-X),min(Y,H-1-Y))/{F},0,1)'[m{n}];"
                 f"[a{n}][m{n}]overlay={mx - F}:{my - F}:enable='between(t,{t0},{t1})'[o{n}];")
    last = f"[o{n}]"
fc = "".join(chain) + last + (
      f"scale={W}:{H}:flags=lanczos,unsharp=5:5:0.5[v1];"
      f"[1:v]scale=250:-1[lg];[v1][lg]overlay=26:30"
      + ("[v2];[2:v]scale=600:-1[ig];[v2][ig]overlay=(W-w)/2:1780-overlay_h/2," if INSTA else ",") +
      f"ass={SUBS}:fontsdir={os.path.expanduser('~/.fonts')},format=yuv420p[v]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VIDEO, "-i", LOGO,
                *(["-i", os.path.join(REPO, "assets/icons/instagram-monsieurvass19.png")] if INSTA else []), "-filter_complex", fc,
                "-map", "[v]", "-map", "0:a", "-r", "30", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                "-af", f"volume={GAIN}dB,aresample=48000,alimiter=limit=0.89:level=false", "-c:a", "aac", "-b:a", "192k",
                "-cutoff", "18000", "-movflags", "+faststart", OUT], check=True)
print("done", OUT)
