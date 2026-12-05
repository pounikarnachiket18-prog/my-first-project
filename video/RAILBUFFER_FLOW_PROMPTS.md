# Side Buffer — Google Flow (Veo) prompts

Shot-by-shot prompts to generate the **working of the side buffer** in Google Flow.
They follow the same scene order as the Remotion build (`src/railbuffer/`), so
Flow clips can be cut in or swapped for any shot.

**Settings for every clip:** aspect ratio **9:16 (portrait)**, 8 seconds, highest
quality model available (Veo 3 / Veo 3 Quality). Turn audio **on** only if you want
Veo's own train sounds; the project already has a sound design track.

**For a consistent train:** in Flow use *Ingredients to Video* (or *Frames to Video*)
and upload one clear frame of your reference locomotive (the red WAP-7-style loco
with the yellow band). Use the same frame in every shot that shows the train.

---

## Paste this block at the start of every prompt (keeps the look consistent)

```
STYLE: premium photoreal 3D industrial render, documentary cinematography, natural daylight, soft haze, shallow depth of field, subtle motion blur, realistic metal (cast iron, polished steel), no text, no subtitles, no captions, no logos, no watermark.

TRAIN: Indian broad-gauge electric train. Locomotive: WAP-7-style electric loco, deep railway-red body, broad yellow horizontal band with a thin cream pinstripe, grey lower skirt and grey roof, near-vertical cab front with two windscreens, a yellow V-shaped chevron on the nose, a large roof headlight above a small destination board, two lower headlights, single-arm pantograph touching the overhead wire. Coaches: ICF-type passenger coaches in the same deep red with the same yellow band and cream pinstripe, grey roof, barred windows, black rubber gangway bellows. Between every coach: two round SIDE BUFFERS (one each side, at the same height, about 1.1 m above the rail) and a screw coupling in the middle.

PLACE: double-line electrified railway through green Indian countryside, concrete sleepers, grey stone ballast, catenary masts, soft green hills in the distance.
```

---

## Shot 1 — Train at speed (0–3 s of the edit)

```
[STYLE + TRAIN + PLACE block]
Low-angle cinematic tracking shot beside the track, camera just above the ballast. The red locomotive rushes towards and past the camera at high speed, three-quarter front view, then the camera tracks smoothly alongside the train as the coaches stream by. Wheels spinning, sleepers and ballast streaking with motion blur, overhead wire glinting in the sun. Powerful, dramatic, steady gimbal movement. No text.
```

## Shot 2 — Push in to the gap between two coaches (3–5 s)

```
[STYLE + TRAIN + PLACE block]
The camera keeps pace with the moving train, then glides sideways and pushes in slowly towards the narrow gap between two red coaches. It settles on the side buffer area: two heavy round buffer heads pressed face to face, the screw coupling hanging between them, ballast moving underneath. One continuous smooth push-in, ending in a close-up of the side buffers. No text.
```

## Shot 3 — Buffer close-up (reference scene A)

```
[STYLE + TRAIN + PLACE block]
Macro close-up between two stationary red coaches, camera slightly above buffer height looking across the gap. Both pairs of side buffers visible: the near pair large in the foreground, the far pair behind it. Each buffer: square mounting plate bolted to the coach headstock, a cylindrical cast-iron buffer body, a polished steel plunger, and a round flat buffer head; the two heads touch face to face. Slow gentle camera drift, crisp detail, oily metal highlights, shallow depth of field. No text.
```

## Shot 4 — X-ray highlight (reference scene B)

```
[STYLE + TRAIN + PLACE block]
Same macro framing between the two coaches. The side buffers are highlighted with a glowing red holographic wireframe outline that pulses twice, showing the buffer shape through a translucent red overlay, like a technical scan. Everything else stays photoreal. Slow camera drift. No text, no labels.
```

*(The "Side Buffer" title for scene C is added in the edit, not in Flow.)*

## Shot 5 — Wide side view, then the jolt (reference scenes D + E)

```
[STYLE + TRAIN + PLACE block]
Wide side-on tracking shot of two red coaches coupled together, moving at medium speed along the track, hills behind. Suddenly the train brakes: the coaches surge into each other with a short jolt, the side buffers between them visibly compress and then spring back, the coach bodies rock slightly and settle. Realistic weight and physics, camera shake on the impact, small dust kicked from the ballast. No text.
```

## Shot 6 — Into the gap, slow-motion compression (reference scene F)

```
[STYLE + TRAIN + PLACE block]
The camera swings around and moves into the gap between the two coaches, close to the side buffers. In slow motion the coaches push together: the round buffer heads press against each other, the steel plungers slide into the cast-iron buffer bodies, then the buffers push back out and the gap opens again. This repeats twice. Smooth cinematic dolly-in ending very close on one buffer head. No text.
```

## Shot 7 — Cutaway: how the buffer works inside (reference scene G)

```
Photoreal 3D technical cutaway on a clean warm off-white studio background, soft studio lighting. A railway side buffer lies horizontally, sliced exactly in half along its length to show the inside, with hatched section faces on the cut. Left: a red-painted coach headstock with a cast-iron mounting bracket and bolted flange plate. Inside the cylindrical cast-iron buffer body: a dark oiled steel coil compression spring, and a polished piston rod running through the centre of the spring. Right: the plunger and round buffer head. A second buffer head from the next coach (dark, solid) pushes in from the right: the buffer head and piston rod slide inward, the coil spring visibly compresses, then the spring expands and pushes the head back out. Repeat three slow cycles. Locked-off camera with a very slow push-in. No text, no labels, no captions.
```

*(Labels for piston rod, compression spring, cylinder (buffer body) and mounting
bracket are added in the edit so they stay sharp and correctly placed.)*

---

### Tips
- If Flow shows the buffers wrongly (e.g. one buffer in the middle), add:
  *"two separate side buffers, one on the left side and one on the right side of the coach end, never in the centre."*
- If any text or logos appear, add: *"absolutely no text, letters or numbers anywhere in the frame."*
- To join shots seamlessly, use the **last frame** of one clip as the **first frame** (Frames to Video) of the next.
- This is a fan-made educational piece, not an official Indian Railways production.
