import React from "react";
import { Composition } from "remotion";
import { Earth90 } from "./Earth90";
import { loadEarth90Fonts } from "./fonts";
import { FPS, TOTAL } from "./timeline";

loadEarth90Fonts();

export const Earth90Root: React.FC = () => (
  <>
    <Composition id="Earth90" component={Earth90} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} defaultProps={{ audio: true }} />
    <Composition id="Earth90Silent" component={Earth90} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} defaultProps={{ audio: false }} />
  </>
);
