#!/bin/bash
# Delivery encode of the stories cut: Remotion picture + story.wav straight from the mix, BT.709. Run from the project folder.
D=$(python3 -c "import json;J=json.load(open('remotion/src/story.json'));print(J['frames']/30)")
ffmpeg -v error -y -i remotion/out/story_raw.mp4 -i remotion/public/audio/story.wav -map 0:v -map 1:a -vf "scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int+bicubic,format=yuv420p" -af "volume=${GAIN:-0}dB,alimiter=limit=0.84:level=false" -c:v libx264 -preset medium -crf 19 -maxrate 14M -bufsize 28M -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -ar 48000 -t $D -movflags +faststart remotion/out/justknowitstories_judge_note_final.mp4
