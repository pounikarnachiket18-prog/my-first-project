import React from "react";
import { Composition } from "remotion";
import { AxleCounter, TOTAL } from "./compositions/AxleCounter";
import { W, H, FPS } from "./theme";

export const RemotionRoot: React.FC = () => (
  <Composition
    id="AxleCounter"
    component={AxleCounter}
    durationInFrames={TOTAL}
    fps={FPS}
    width={W}
    height={H}
    defaultProps={{ frames: "renders", step: 1 }}
  />
);
