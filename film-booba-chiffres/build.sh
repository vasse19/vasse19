#!/bin/sh
# Reconstruit le film. LIB = dossier de la bibliothèque lemo-opuscar ; ffmpeg 7+ requis.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
export LIB="${LIB:-$HOME/lemo-opuscar}"
cd "$LIB"
"$LIB/.venv/bin/python" "$HERE/mix.py" & MIX=$!
node core/render/video.mjs "$HERE" --fps 24 --size 1080x1920 --workers "${WORKERS:-4}" --out "$HERE/out/video.mp4"
wait $MIX
LEMO_COLOR=bt709 sh core/render/mux.sh "$HERE/out/video.mp4" "$HERE/out/mix.wav" "$HERE/../booba_ses_chiffres_voix_vass.mp4" 24 0
