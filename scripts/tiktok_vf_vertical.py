"""French version of a vertical TikTok that already has English captions burned in: the video stays vertical as it is
(upscaled to 1080x1920), the English caption band is blurred out and the French subtitles are written in its place, his logo
top left (as on his Shorts), original sound (safety limiter only, optional gain).
usage: tiktok_vf_vertical.py VIDEO CUES.txt OUT.mp4 MASK [GAIN_DB]
MASK: x:y:w:h of the English caption band in source pixels, or « none » (no captions to hide: French ones in the lower third).
CUES.txt: one cue per line, « start|end|A, B or C|text » — A white, B yellow, C light blue (same colours as the source captions)."""
import sys, os, subprocess

VIDEO, CUES, OUT, MASK = sys.argv[1:5]
GAIN = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
LOGO = os.path.join(REPO, "showreel/assets/logos/monsieur-vass.png")
W, H = 1080, 1920
vw, vh = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                           "-of", "csv=p=0", VIDEO]).decode().split(",")[:2])
k = W / vw
if MASK != "none":
    mx, my, mw, mh = map(int, MASK.split(":")); cy = int((my + mh / 2) * k)   # French subtitles centred on the old English line
else: cy = int(H * 0.80)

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

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""]
for line in open(CUES, encoding="utf-8"):
    if not line.strip() or line.startswith("#"): continue
    s, e, who, txt = line.rstrip("\n").split("|", 3)
    pop = rf"{{\an5\pos({W // 2},{cy})\fad(40,40)\fscx88\fscy88\t(0,90,\fscx100\fscy100)}}"
    ass.append(f"Dialogue: 0,{ts(float(s))},{ts(float(e))},{who},,0,0,0,,{pop}{txt}")
SUBS = os.path.splitext(OUT)[0] + ".ass"
open(SUBS, "w", encoding="utf-8").write("\n".join(ass) + "\n")

F = 18                                                # feathered edges so the blurred band does not read as a box
fc = ((f"[0:v]split[a][b];[b]crop={mw + 2 * F}:{mh + 2 * F}:{mx - F}:{my - F},boxblur=16:4,eq=brightness=-0.10,format=rgba,"
      f"geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='255*clip(min(min(X,W-1-X),min(Y,H-1-Y))/{F},0,1)'[m];"
      f"[a][m]overlay={mx - F}:{my - F},") if MASK != "none" else "[0:v]") + (
      f"scale={W}:{H}:flags=lanczos,unsharp=5:5:0.5[v1];"
      f"[1:v]scale=250:-1[lg];[v1][lg]overlay=26:30,"
      f"ass={SUBS}:fontsdir={os.path.expanduser('~/.fonts')},format=yuv420p[v]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VIDEO, "-i", LOGO, "-filter_complex", fc,
                "-map", "[v]", "-map", "0:a", "-r", "30", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                "-af", f"volume={GAIN}dB,aresample=48000,alimiter=limit=0.89:level=false", "-c:a", "aac", "-b:a", "192k",
                "-cutoff", "18000", "-movflags", "+faststart", OUT], check=True)
print("done", OUT)
