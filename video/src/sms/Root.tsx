import React from "react";
import { Composition } from "remotion";
import { Film } from "./Film";
import { FPS, TOTAL } from "./theme";

export const Root: React.FC = () => (
  <Composition id="SmsReel" component={Film} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} />
);
