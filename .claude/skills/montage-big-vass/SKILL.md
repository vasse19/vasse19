---
name: montage-big-vass
description: House editing style of Monsieur Vass / "le Big Vass" (French music, culture and sport creator). Use for any request to edit, analyse or re-cut one of his videos (Shorts, Reels, TikTok, YouTube long-form), make a thumbnail, a 3D title or an intro, or when he says "comme d'habitude".
---

# Montage « comme d'habitude » — Monsieur Vass

Speak French to him. **His channel has three pillars: MUSIQUE, CULTURE, SPORT** (decided 2026-11-01). Teasers,
showreels and chapter cards are organised around them; classify every video or clip he sends into one pillar. He films face-cam (car, home studio, hoodie and glasses) and a split-screen
podcast with a guest; topics are rap, music culture, celebrities, sport (he supports Chelsea).
Sign-off: « C'était le Big Vass pour vous servir ».

## What works on his TikTok (@monsieurvass19, stats 6 oct – 2 nov 2026)

118.7 K followers; 28 days: 2.3 M views, 993 K viewers of whom 507 K new, 86 % from For You. Viewers: Côte d'Ivoire
26.5 %, France 25 %, USA 6.8 %, Togo 6.4 % — but followers are only 5.4 % French: French viewers watch without following.
Top 7 (68–141 K views each) are all **reaction videos**: his face with headphones on top, the clip below, one
first-person hook line on the cover (« Écoute le beat seulement », « J'avais appris que… », « Mbappé sera Ballon d'or »,
« L'un des meilleurs teaser du rap français », « Les gens pensent que les artistes me payent en secret… »). Topics mix
Ivorian music, French rap, US rap and football. So: hook = his own short first-person sentence (curiosity / emotion),
reaction layout when a clip is the subject, sport reactions are worth more of the schedule, ask to follow in the video.

## Workflow

1. **Analyse first** when asked « analyse la vidéo »: specs, loudness (`hyperframes audio <file> --json`),
   transcript table with timestamps, strengths, weaknesses, what the edit would do. Then wait.
2. **Ask for the images** he wants on mentions (artist photo, covers, logos, clips). Never redraw a logo
   from memory; the sandbox cannot download them (most sites are blocked), so he sends them.
3. **Edit**: vertical Shorts now default to the **Kali Muscle style** (`scripts/vlog_kali.py`, reference:
   `wantche_platinum_trapper.mp4`, chosen by him on 2026-11-01: « on va rester sur ce genre de style »).
   Copy the script and change only the transcript fixes, DROP list, SCENES, OVER overlays, CARDS, emphasis
   words, burns and risers. Ask for a clean artist cut-out (PNG) when an artist is the topic: he prefers his
   own cut-outs to GrabCut. Older looks stay available: `scripts/vlog3.py` (plain face-cam),
   `scripts/podcast3.py` (split-screen podcast), `scripts/longform.py` (YouTube 16:9 long-form: hook, his
   intro kept, chapter cards, keyword captions, end screen, chapter list). Render into the scratchpad,
   verify, then copy into the repo. Keep his opening line (« Les amis… ») unless it is unclear; only cut
   repeats inside it.
4. **Verify before sending**: contact sheet of key frames, loudness, and a scan for digital-silence
   windows (`< -100 dB`) over the whole file, especially the last 3 s.
5. Commit + push, send the file, then a short French recap with what to check
   (words guessed by ear, passages removed, copyright notes).

## His library (`assets/`)

Transitions, sounds and backgrounds he supplied, kept in the repo (see `assets/README.md`); `vlog3.py` and
`vlog_kali.py` copy them into the work folder automatically. Add every new element he sends there too.

- `assets/transitions/burn-transition-12.mp4`: his « Burn Transition » (peak frame 11, then black)
- More transitions he supplied (screen blend, align the peak on the cut): `burn-transition-17.mp4` (16:9, longer orange burn, peak frame 19 = 0.63 s; crop the centre for vertical), `red-flash-39.mp4` (red flash, peak frame 17 = 0.57 s, with sound), `bw-flash-33.mp4` (black & white flash, full white frames 3–6 at 23.976 fps), `light-flash-23.mp4` (soft pink/white flash, peak frame 5 = 0.21 s). Vary them: not the same transition twice in a row
- `assets/overlays/brush-circle.mov` (thick white paint ring, stop-motion, small hole: it covers what is under it, so use it big behind a title or as a flash, never to circle an object; to circle something draw an animated neon ellipse as in `kali_himra_crane.py`) and `embers-motion14.mp4` (orange embers on dark blue, screen blend over a scene, or as a text background)
- `assets/sfx/riser-metallic-transition.mp3`: suspense riser (peak 2.95 s), plus `synth-whoosh/hit/click.wav`
- `assets/sfx/cash-ding.mp3` (peak 0.4 s, on money figures), `money-counter.mp3` (under number counters), `goal-crowd.mp3` (peak 0.5 s, goals and sport hype): placed as in `scripts/kali_yan.py`; also `beep-censure.mp3` (censor beep, trim to the word), `camera-shutter-long/short.mp3` (photo reveals; long one is hot, gain ≤ 0.5), `sparkle.mp3` (gold/shine reveals), real whooshes `whoosh-1..4.mp3` (prefer them over `synth-whoosh.wav`, vary between them), `uhh.mp3` (awkward moment; very hot, gain ≤ 0.25)
- `assets/backgrounds/red-gradient.mp4`: animated red gradient for neon text screens
- `assets/overlays/torn-paper-banner-{red,blue}.mp4`: green-screen torn-paper header (key `colorkey=0x1DDA0B:0.25:0.08`, covers y < 640, turns black at 9.8 s): use for a neon title over the face-cam
- `assets/overlays/eye-tear-paper.mp4`, `eye-shatter.mp4`, `hand-tear-paper.mp4` (key `0x40F800`), `eye-paper-unfold.mp4` (key `0x18FF07`), `tape-strip-flat/wide.mp4` (key `0x00AF3F`): collage-style reveals and tape to stick photos/covers
- `assets/3d/lightning-{white,orange,gradient,gold}.png`, `paper-peel-dark.png`, `money-stack-{teal,pink,gold,white}.png` (money), `heart-gold.png`, `music-note-{gold,red,gradient}.png`, `wifi-{red,gradient}.png`: transparent 3D elements to pop on strong words or behind titles
- `assets/icons/*.png`: white glowing people pictograms (celebration, duo, team, helping hand, carrying a friend), transparent 1080×1080: pop them on paper/red backgrounds for relationship stories (manager, collab, solidarity) and for schemas in explainer videos

## Style parameters

| Element | Setting |
|---|---|
| Output | 1080×1920, 30 fps, H.264 CRF 19, AAC 192k (YouTube long-form: 1920×1080) |
| Hook | 3D title card on frame 1 (`kind: "hook"`), over the artist photo or the strongest line |
| Jump cuts | silences from audio energy: frames below median − 10 dB for ≥ 0.16 s are cut, 0.05 s kept each side; also drop repeats, stutters, filler. Keep the sign-off whole (it is spoken softly) |
| Reframing | shot change every ~2–3 s (Shorts) or 5–8 s (long-form), cycle MED / TIGHT / WIDE, face-tracked; punch-in on emphasis words and on each cut |
| Captions | one word at a time, uppercase, Inter ExtraBold 104 px (font choice pending: Montserrat Black or Anton proposed), yellow `&H0000E5FF`, 8 px black outline + shadow, pop 72 % → 108 % → 100 %, y ≈ 1420 (1600–1620 over B-roll) |
| Emphasis | names / brands in white `&H00FFFFFF`, strong words in red `&H002A2AFF` with a small zoom |
| 3D cards | `scripts/fx3d.py` `text3d`: top line chrome, following lines red, InterDisplay Black Italic, rotated 5°, red blurred backdrop (`card`), over footage (`over`), or end card |
| End card | « LE BIG / VASS » + `showreel/assets/logos/monsieur-vass.png`, replacing any CapCut outro |
| Call to action | **Every Short, since 2026-12-21** (« pour chaque short, à la fin de la vidéo, faut mettre un call to action »): last step `scripts/add_cta.py IN OUT` (red « ABONNE-TOI ! » button, « LIKE · COMMENTE · PARTAGE », Insta badge @monsieurvass19, sparkle, last 3.2 s). Band layouts (`tiktok_sous_titres.py --insta`): `--y 330 --no-insta`; vertical translations (`tiktok_vf_vertical.py ... --insta`): `--y 1220 --no-insta` (clear of the subtitles) |
| B-roll | photo/cover as a card with gold rim over its own blurred copy; footage: 16:9 centred over blurred copy, or cropped vertical on the subject; muted |
| Transitions | his « Burn Transition » clip, screen-blended, peak (0.39 s in) on 4–5 key moments, its own whoosh |
| SFX | synthesized whoosh on cuts and B-roll, low hit on cards |
| Grade | unsharp 0.5, contrast 1.06, saturation 1.08, light vignette, fine grain |
| Audio | **Since 2026-11-14 he wants his voice as recorded** (« est-ce que le son tu peux le laisser comme c'était »): no denoise, no compressor, no `loudnorm`, no gain; only `aresample=48000,asetpts=N/SR/TB` before `amix` (else the voice drops out at the end) and a safety `alimiter` (0.7–0.89, lower it until the AAC true peak is ≤ −0.5 dBFS: his takes often clip at +1.5 dBFS). Examples: `kali_biama_complet.py`, `kali_amekazrai.py`, `longform_bilan.py`. Only for a very quiet source (< −20 LUFS) ask before raising it |

## Kali Muscle style (`scripts/vlog_kali.py`): the default for Shorts

When he asks for « la même » as the Kali Muscle shorts: motion-design intro over his voice on his red gradient
clip (`Copy_of_Red.mp4`) + drifting grid + embers; neon text in Anton (light core, coloured glow): lines that
stack and pop, typewriter with a white cursor and key clicks; cut-out artist (GrabCut + hole fill, white glow);
covers with glowing rim; counter for numbers (« 6 MILLIONS »); flags drawn in code; face-cam punch-ins every
~2 s, overlays on the dimmed face instead of captions, tunnel vignette on the strongest line; his
`Burn_Transition_12.mp4` (peak frame 11, then black) and `SFX - Riser Metallic Transition.mp3` (peak 2.95 s)
before big reveals; neon yellow Anton 172 captions elsewhere; 3D cards and the end card as usual.

How a new Short is built (copy the closest script, change only its data blocks):
- References: `kali_didib.py` (portrait phone source), `kali_suspect95.py` (tweet card with highlighted
  lines, video clip span), `kali_djkhaled.py` and `kali_dopelym.py` (**sideways 1080p50 camera source**:
  `transpose=1` in the cut, `SW, SH = 1080, 1920`, loud source so `volume=-2dB`; artist grids; `vclip()` for
  his supplied clips). All times in SCENES / OVER / CARDS are written in **source seconds** through `R = remap`.
- Blocks to edit: transcript fixes (`ren/rm/add` by time), `NOCAP_SRC` (unclear words: audio kept, no
  caption), `DROP` (repeats/unclear only — he wants his opening line and his sign-off kept), images, SCENES,
  OVER, CARDS (hook on frame 1, one or two 3D cards, end card), emphasis words, sounds (clicks, risers, burns).
- His camera files (`00xxx_compresse.mp4`) arrive lying on their side: rotate with `transpose=1` (head to the
  top) and send him the upright copy as `00xxx_redresse.mp4` when he asks « ajuste la rotation ».
- Artist grids: 2×2 or 3+2 cards of 320–370 px with the name under each, popping when he says the name;
  never the same artist twice. Photos with TikTok/GQ/watermarks: crop them out (bottom 10 %, or 70 % centre
  crop for TikTok reposts, whose 16:9 band sits at y 318–642 in 576×1024). He sends artist photos in the order
  he names them; if a photo looks mismatched, say so.
- Before sending: contact sheet at 2 fps (text overflow at 1080 px: keep neon lines ≤ ~15 characters at
  size 190, smaller beyond), loudness −14 LUFS, true peak ≤ −0.5 dBFS, no digital silence, words_final check
  for duplicated words where two transcripts were merged.
- Finished files at the repo root with a short slug (`didib_triche_ou_strategie.mp4`, `dopelym_concert_paris.mp4`…);
  commit, push, send, then a French recap with what to check.

## Video from a voice note: `scripts/kali_vocal.py`

Reference `kadja_ou_est_il.mp4`. No face-cam: every moment has a scene (photos, covers, his clips), neon captions all
along at y 1660, his Monsieur Vass logo top-left pulsing with his voice, a waveform under the captions, burns at
chapter changes, 3D hook/cards/end card. Same transcript workflow (send him the numbered lines to correct first).
More examples: `kali_orangedays.py` (event: posters, a highlighted Facebook post, « ENTRÉE GRATUITE » 3D card),
`kali_amekazrai.py` (artist grid, his official clip behind the hook, featured artist read off the clip's cover),
`kali_shogun_top5.py` (a ranking: big neon N°1–N°5, the title typed, a leaderboard that fills up). Never let a scene
start empty: put his current sentence on screen from the scene's first frame.

## « Monsieur Vass réagit » (his best format): `scripts/kali_react.py`

Reference `reaction_qualite_quantite.mp4`. His source is already composed (face-cam y 0–690, clip below, often 60 fps
→ extract at fps=30). Keep the layout; add his own first-person hook line in a white header box (≤ 1040 px wide, all
video long), neon captions on the seam, neon overlays + emoji on the clip, « ABONNE-TOI POUR LA SUITE » mid-video,
short end screen « ABONNE-TOI / LE BIG VASS ». No 3D cards: the hook is his sentence.

## Split-screen interview → Short: `scripts/kali_split.py`

Reference `famille_et_business_short.mp4`: his interviews arrive as a 1080×1920 top/bottom split (positions may swap at
a cut). Keep both halves, cut to the best lines (~45 s, no repeats), name tags in the corners (« LE BIG VASS » in
yellow, guest in white), neon overlays and captions on the seam (y 960), 3D hook + conclusion, then an end screen
« LA SUITE SUR YOUTUBE / LIEN EN BIO » when the full version is on YouTube.

## Backgrounds: vary them

He asked (2026-11-02) to vary the grids from time to time: alternate scene backgrounds between his red gradient,
the black grid, and his grid papers red / blue (`assets/backgrounds/grid-paper-*.png`, `kali_fx.bg_for(scene_index)`),
and use the torn-paper banners now and then as a header. Never the same background for three scenes in a row.

## Watermarks on other people's clips

He asked to blur them: blur the TikTok zones in the source frame before cropping and **credit the account on screen**
(« SOURCE TIKTOK : @compte », small, bottom) — never remove the attribution entirely. Keep the blur boxes **small**
(he asked « la taille du floutage fait en minime »): only the logo + handle, e.g. in a 576×1024 repost ~170×100 at
(0, 462) and ~156×104 at (420, 792), wider only for a long handle (`wm()` in `kali_biama_complet.py`). Read the handle
on the clip's TikTok end card (zoom on the search bar) to credit it.

## 3D and circling

When he asks for « des animations 3D »: 3D blocks (`block()` from `fx3d.text3d`) for the hook, one title scene and one
or two cards, plus his 3D PNGs (`assets/3d/`, lightning, money, notes…) popping at ~760 px on strong words
(`bolt()` in `kali_biama_complet.py`). To circle something in a photo, draw an animated neon ellipse
(`kali_himra_crane.py`), not `brush-circle.mov`.

## Teaser (US-creator style): `scripts/teaser.py`

Reference `teaser_le_big_vass.mp4` (30 s vertical; chapters MUSIQUE / CULTURE / SPORT, cold open on his
interview line, clips from `assets/extraits/<pilier>/`): cold open with his voice in letterbox, record-scratch freeze
frame in B&W (« OUI, C'EST MOI. / LE BIG VASS »), countdown 3-2-1 with the riser into a drop, four chapters
(card on 1 beat + four 2-beat flashes from his finished edits, punch-in + RGB split + flash on each cut, two
punchlines with his voice and the beat ducked), hard stop « VOUS N'ÊTES PAS PRÊTS. », gold 3D intro, end card
« BIENTÔT. / ACTIVE LES NOTIFS ». Beat synthesized in the script (trap 140 BPM, A minor): no copyright claim.
Shared graphics live in `scripts/kali_fx.py`.

## Thumbnails and titles

`scripts/thumb3d.py` style (like his « MOTEUR COUPÉ » reference): two words, one chrome one glossy red,
3D extrusion, red brush stroke, red mood light, gentle skin smoothing (bilateral at source resolution,
no heavy sharpening). 3D gold intro: `remotion/` composition `GoldIntro` (Remotion + Three.js).

## Constraints to remember

- Uploads are capped at 30 MB: ask for 1080p at ~3.5 Mb/s, 1-minute pieces for long videos, or a
  low-res preview first and then 1080p cuts of the chosen moments.
- No network for youtube.com, capcut.com, Hugging Face, jsDelivr; Google Fonts and npm/PyPI/GitHub work.
- Transcription: Parakeet (word timings, `scripts/asr.py`, `asr_words_win.py` on short windows) and
  Whisper (`whisper FILE --lang fr`) to cross-check. Never invent captions for unclear passages: cut or ask.
- Background renders: never `pkill -f` a pattern that appears in your own command line; when piping
  frames, close and kill the decoder after the loop.
- Mention copyright risk once when he supplies press photos, logos or trailers.
- Long sources (> 2 min): extract each kept segment to its own file with an exact frame count
  (`-frames:v N -t N/30`, audio padded/trimmed to the same length), then the concat demuxer. One filter
  graph with dozens of `trim`s is killed for memory, and `-t` alone adds a frame here and there, which
  drifted lip sync by 0.8 s over 86 segments. Always compare the cut file's video and audio durations.
- Audio mux: end the chain with `aformat=sample_fmts=s16:channel_layouts=stereo` before the AAC encoder; with float input a
  stereo source came out at +1.6 dBFS true peak despite the 0.75 limiter. Always check `ebur128=peak=true` (≤ -0.5 dBFS).
  Also encode AAC with `-cutoff 18000`: his camera audio has hiss above 18 kHz that made the 192k AAC overshoot by
  +3 dB (−3.3 dBFS wav → −0.3 dBFS mp4).
- « Enlève les blancs + envoie les sous-titres pour qu'on corrige »: `scripts/cut_silences.py SRC words.json OUT.mp4 OUT.srt
  --transpose --fixes fixes.json` → rotated, silences cut (frame-exact), −14 LUFS, plus `.srt` and a numbered `.txt`;
  mark doubtful words as `[mot ?]` in the fixes.
- Long-form captions: he prefers **keywords only** (pertinent words, names: « BALOO », « INCROYABLE »),
  not full subtitles; keep his own intro as is. He asked for them **big and plain** (« rajoute du gros texte
  simplement »): Anton 230 at y 840 on 1920×1080 (`longform_bilan.py`). Cap the video bitrate (`-b:v 1600k`) so a
  ~7 min 1080p file stays under GitHub's 100 MB; give him the chapter list for the YouTube description.
- Cutting: besides silences, cut **breaths between sentences** (quiet, little energy under 1 kHz, between two words;
  keep 0.08 s of tail and 0.06 s before the next onset) and filler repeats. Drop the **first** of two repeated phrases
  so the kept one stays whole, and find exact bounds from the audio energy when the ASR stamps are rough. In the
  word-gap rule, treat numbers **and acronyms** (GTA = « G-T-A ») as longer than their letters, or « VI » gets cut.
  After rendering, re-transcribe the cut in short windows and compare with the source: a missing word at a window
  edge is usually the ASR, a missing word at a cut is a real clip to fix. If he says a cut is too chopped, rebuild on
  the full take he sends with fewer drops (`kali_biama_complet.py`).

## « Preuves » animées : mix video essay × Kali (`scripts/proof_fx.py`)
Studied from a Louaista video essay (« Kendrick Lamar Was Right About Drake… »): voice-over, every claim backed by an
on-screen proof, hard cuts, real reaction clips with their own sound. He wants it mixed with the Kali style. Module:
- `make_card` + `draw_stream_card`: song card (cover, title, artist, platform pill) that pops in with a 3D tilt, neon
  counter of views / streams counting up (money-counter SFX, cash-ding at the end).
- `tilt_shot` + `draw_article`: article / tweet capture slightly tilted in 3D, camera from wide to close-up on the headline,
  yellow highlighter sweeping the key words, strong vignette, neon keyword at the bottom (camera-shutter, sparkle, hit).
- On his red/black grid background with embers, burn transition between proofs; works in 16:9 and 9:16 (`Canvas(W, H)`).
Demos: `assets/demos/preuves-kali-16x9.mp4`, `preuves-kali-9x16.mp4`. Needs HIS real captures (never fake an article or a
platform page); counters must use real figures he gives.

## Style papier (collage) — test 2026-12-30
He sent an editing demo (« Avant / Après », the 'AFTER' part) and asked for that look on his Fally Ipupa facecam:
`scripts/papier_fx.py` (helpers) + `scripts/papier_fally_aigle_afrique.py` → `fally_aigle_afrique_papier.mp4`.
Crumpled paper backgrounds (kraft / grey / navy / cream) changing with each idea, one big keyword title per idea (torn paper
strip, Anton, typewriter Special Elite, handwriting Caveat), his facecam cut out with rembg `u2net_human_seg` (masks at 15 fps,
the black chair removed at his sides) in B&W with a thick coloured sticker outline over a rough circle, the artist's images as
taped torn photos, rubber stamps, a ticket, hand-drawn arrows, small white caption box (active word black, others grey),
torn-paper slide transitions with a rip sound. Still the logo top left and the CTA (`add_cta.py`, default y) at the end.
**Default for his facecam Shorts since 2026-12-30 (« pour le moment on va tester le style papier »)**, until he says otherwise;
Kali on request. His preferences on it: his head keeps its natural position (no auto-centring — he tried it and reverted),
risers from `assets/sfx/riser-metallic-transition.mp3` (the 1.0–3.0 s build-up) ending on each big reveal + synth-hit.
Ask him for 4-5 visuals (covers, stage photos, posters) per video: the style needs images.
