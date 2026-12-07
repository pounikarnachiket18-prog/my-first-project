import React from "react";
import { Composition } from "remotion";
import { AxleCounter, TOTAL } from "./compositions/AxleCounter";
import { Cover } from "./compositions/Cover";
import { W, H, FPS } from "./theme";

export const RemotionRoot: React.FC = () => (
  <>
  <Composition id="Cover" component={Cover} durationInFrames={1} fps={FPS} width={W} height={H} />
  <Composition
    id="AxleCounter"
    component={AxleCounter}
    durationInFrames={TOTAL}
    fps={FPS}
    width={W}
    height={H}
    defaultProps={{ frames: "renders", step: 1 }}
  />
  </>
);
