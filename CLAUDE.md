# vasse19 — video editing for Monsieur Vass

The owner is a French creator (« le Big Vass »). Reply in French. Channel pillars: MUSIQUE, CULTURE, SPORT.

- Editing style, workflow and parameters: `.claude/skills/montage-big-vass/SKILL.md` — use it whenever he
  asks to edit or analyse a video, or says « comme d'habitude ».
  Shorts: since 2026-12-30 he is testing the paper-collage style (« style papier »: `scripts/papier_fx.py`, reference
  `fally_aigle_afrique_papier.mp4`, see the skill) — use it for his facecam Shorts until he says otherwise. The Kali Muscle
  style (`scripts/vlog_kali.py`, reference `wantche_platinum_trapper.mp4`) stays available on request.
  Every Short ends with a call to action: run `scripts/add_cta.py` as the last step (see the skill).
  Translations: add his Instagram badge @monsieurvass19 (`tiktok_sous_titres.py --insta`).
- Tools: run `bash tools/setup.sh` if `whisper`, `hyperframes` or the Python venv are missing (see `tools/README.md`).
- Scripts: `scripts/` (Python + ffmpeg pipelines), `showreel/` and `showreel-vertical/` (HyperFrames),
  `remotion/` (Remotion + Three.js 3D intro).
- Brand assets: `showreel/assets/logos/monsieur-vass.png`; his transitions, sounds and backgrounds: `assets/`.
- Finished videos live at the repository root; translated videos (`*_vf.mp4`) go in `traductions/`.
