#!/bin/bash
# One-minute cut: whole film sped up, voices keep their natural pitch. Run from the project folder after final_encode.sh.
S=${1:-59.8}; K=$(python3 -c "print(81.2/$S)")
ffmpeg -v error -y -i remotion/out/film.mp4 -i remotion/public/audio/film.wav -map 0:v -map 1:a -vf "setpts=PTS/$K,fps=30,scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int+bicubic,format=yuv420p" -af "atempo=$K,alimiter=limit=0.84:level=false" -c:v libx264 -preset medium -crf 20 -maxrate 14M -bufsize 28M -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -ar 48000 -t $S -movflags +faststart remotion/out/indian_courtroom_1min.mp4
