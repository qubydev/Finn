#!/bin/zsh
# Render a review sheet of a character: 4 full-body views + 4 head close-ups.
#   src/tools/review.sh girl_lead/girl_lead.blend /tmp/review
# -> <outdir>/body.jpg and <outdir>/head.jpg
B=$1; O=$2; mkdir -p "$O"
T="$(dirname "$0")"
blender -b "$B" -P "$T/render_previews.py" -- "$O" idle 0 front,q34,side,back,face,face34,faceR,back34H 2>&1 | grep -E "Error|Traceback"
cd "$O" && \
ffmpeg -v error -y -i front.png -i q34.png -i side.png -i back.png -filter_complex "hstack=inputs=4,scale=2000:-1" body.jpg && \
ffmpeg -v error -y -i face.png -i face34.png -i faceR.png -i back34H.png \
  -filter_complex "[0]crop=900:1000:0:0[a];[1]crop=900:1000:0:0[b];[2]crop=900:1000:0:0[c];[3]crop=900:1000:0:0[d];[a][b][c][d]hstack=inputs=4,scale=2000:-1" head.jpg && \
echo "wrote $O/body.jpg $O/head.jpg"
