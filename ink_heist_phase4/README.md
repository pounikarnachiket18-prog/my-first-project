# Ink-heist reel: Phase 4 (00:18–00:24), stained money and bank rejection

Phase 4 of the 5-phase, 25-second vertical recreation of the "In Plain Motion" ATM-theft reference.
It covers reference time 00:18.000–00:24.000 and is 180 frames at 30 fps, 1080×1920, with no captions.

## Shot list (matched to the reference frame by frame)

| Frames | Ref time | Shot |
|---|---|---|
| 1–55 | 18.00–19.83 | Slow push-in on the two ink-stained ₹500 bundles in front of the forced ATM. A cyan scan line sweeps across the upper bundle (18.20–18.75) and reveals white paper layers where the ink has soaked in. A red X pops on at 19.20, and the top note starts to peel at 19.80. |
| 56 | 19.87 | Hard cut to a wide shot of the opened mustard/charcoal ATM. The charcoal steel cash box is open, an inked note sits on its lip and the stack is bottom-left. |
| 56–60 | 19.87–20.00 | Fast pan right to the bank façade as the note flies out. |
| 60–65 | 20.00–20.17 | Dolly in to the wall-mounted BANK note slot, where the note lands. |
| 65–90 | 20.17–21.00 | Slow push. The indicator goes green → red at 20.50 and the note is pushed back out to the left. |
| 90–97 | 21.00–21.23 | Defocused pull-back to the façade with the BANK fascia. |
| 97–180 | 21.23–24.00 | Clean ₹500/₹200 notes fly in and settle. The camera dollies in with growing depth of field. The ink-stained ₹500 rises above the clean fan (22.25–22.70), a light sweep crosses it (22.70–23.00) and a red X pops on at 23.90. |

## Design rules (shared by all phases)

- **Bank:** brick wall, cream stone bands, plinth and cornice, a dark-maroon fascia with cream "BANK" letters, and a dark-maroon wall slot panel.
- **ATM:** mustard-yellow body with charcoal trim. **Cash box:** charcoal steel.
- **Ink:** purple security ink (#9B22E0).
- **Notes:** stylised ₹500 (stone grey) and ₹200 (yellow). They carry no issuer text, real portrait or serials.
- **No added text:** no captions, subtitles, watermarks or new branding.

## Build

```bash
pip install bpy==5.3.0 pillow
python blender/make_textures.py                       # notes, inked notes
python blender/phase4_scene.py --render               # 180 frames -> frames/
bash tools/assemble.sh                                # -> out/phase4_stained_money_bank_rejection.mp4
```

Preview: `python blender/phase4_scene.py --render --scale 30 --samples 8 --frames 1,40,57,66,100,180`.

## Outputs

- `out/phase4_stained_money_bank_rejection.mp4`: the 6.000 s segment.
- `out/phase4_first_frame.png`: the 00:18.000 frame, to check against Phase 3's last frame.
- `out/phase4_final_frame.png`: the 00:24.000 frame, the continuity reference for Phase 5.
