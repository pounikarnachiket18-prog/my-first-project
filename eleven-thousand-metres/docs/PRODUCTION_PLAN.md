# Production plan

**Idea.** One small orange capsule, *Hadal-1*, goes from a bright deck to the bottom of a trench. Light, colour and safety are taken away one at a time.

**Change of direction.** The first plan ended on a silhouette. The client then supplied three reference clips: a kraken behind a small submarine, a shark and squid fight, and a canyon reveal of two giants. The film now has those three beats, with original creature designs. The final beat replaces the silhouette ending.

| Stage | Method |
|---|---|
| Capsule | One model used in every scene: orange shell, spherical window, six headlights, sonar, manipulators, lifting frame. Just KnowIt logo on both sides, the stern and the nameplate |
| Creatures | One purpose-built mesh per species, re-posed every frame |
| People | MakeHuman bodies with their own skeleton and arm reach |
| Light | Sun and sky at the surface; below that, measured colour loss with distance. Red goes first |
| Water | Haze, beams, shafts and marine snow are computed from each frame's true depth |
| Rendering | Cycles at 720 × 1280, denoised, enlarged to 1080 × 1920. Water, snow and grain are made at full size |
| Motion | Every second frame is rendered, plus every frame with fast action. The remaining calm frames are built from their two rendered neighbours |
| Sound | Narration first. Music and effects drop under it. True silence before the last sound |
