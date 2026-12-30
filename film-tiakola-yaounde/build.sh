#!/bin/sh
# Reconstruit le film. LIB = dossier de la bibliothèque lemo-opuscar ; ffmpeg 7+ requis.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
export LIB="${LIB:-$HOME/lemo-opuscar}"
cd "$LIB"
"$LIB/.venv/bin/python" "$HERE/voix.py"; "$LIB/.venv/bin/python" "$HERE/mix.py"
node core/render/video.mjs "$HERE" --fps 24 --size 1920x1080 --workers "${WORKERS:-4}" --out "$HERE/out/video.mp4"
LEMO_COLOR=bt709 sh core/render/mux.sh "$HERE/out/video.mp4" "$HERE/out/mix.wav" "$HERE/../tiakola_yaounde_youtube.mp4" 24 0
