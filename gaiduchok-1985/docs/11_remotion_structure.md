# 11 Remotion project structure

```
remotion/
  src/index.ts        entry
  src/Root.tsx        composition "Gaiduchok", 1080x1920, 24 fps, 2640 frames
  src/Film.tsx        shot sequence, black at the end
  src/shots.json      written by docs/build_plan.py
  public/shots/ID/    graded frames per shot (when rendered)
  public/audio/       seven stems (when made)
```

- **Branding:** none in Remotion. The JUST KNOW IT logo exists only inside the 3D town, as a painted shop signboard on the five-storey block. No watermark, overlay or logo card. It is the one deliberate anachronism in the street.
- **Unbuilt shots** show a plain card with the shot number, so timing can be reviewed early.
- Blender makes every picture. Remotion only cuts and places audio. No fake camera shake or stock transitions.
- The skeleton is separate from the existing `video/` project, which is untouched.
