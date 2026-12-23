import React from "react";
import {Composition} from "remotion";
import {Film} from "./Film";
import {FPS} from "./data/shots";
import {TOTAL_S} from "./data/timing";

export const RemotionRoot: React.FC = () => (
  <Composition id="MaharashtraExpress418" component={Film} width={1080} height={1920} fps={FPS} durationInFrames={Math.ceil(TOTAL_S * FPS)} />
);
