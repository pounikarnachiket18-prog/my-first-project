// Separate entry so this reel bundles without the other compositions (they fetch Google Fonts).
// Render: npx remotion render src/speedbreaker/index.tsx SpeedBreaker out/speed_breaker.mp4
import React from "react";
import { Composition, registerRoot } from "remotion";
import { SpeedBreaker, SB_FRAMES } from "./SpeedBreaker";

const SBRoot: React.FC = () => (
  <Composition id="SpeedBreaker" component={SpeedBreaker} durationInFrames={SB_FRAMES} fps={30} width={1080} height={1920} />
);
registerRoot(SBRoot);
