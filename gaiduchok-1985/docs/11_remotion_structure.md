# 11 Remotion project structure

```
remotion/
  src/index.ts        entry
  src/Root.tsx        composition "Gaiduchok", 1080x1920, 24 fps, 2640 frames
  src/Film.tsx        shot sequence, logo moment, end card
  src/Brand.tsx       JUST KNOW IT logo moment and end card
  src/shots.json      written by docs/build_plan.py
  public/brand/       logo files
  public/shots/ID/    graded frames per shot (when rendered)
  public/audio/       seven stems (when made)
```

- **Branding:** your logo appears once in the middle, 69.6 to 72.8 s, over the open sky of street shot 5C, then on the 3 s end card. There is no watermark on the rest of the film. It is an overlay, so no 1985 sign or vehicle carries it.
- **Unbuilt shots** show a plain card with the shot number, so timing can be reviewed early.
- Blender makes every picture. Remotion only cuts, places audio, and adds the logo moment. No fake camera shake or stock transitions.
- The skeleton is separate from the existing `video/` project, which is untouched.
