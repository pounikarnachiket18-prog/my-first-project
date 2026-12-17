import React from "react";
import { Composition } from "remotion";
import { BladeLifter, TOTAL } from "./BladeLifter";

export const Root: React.FC = () => (
  <>
  <Composition
    id="BladeLifterIndia"
    component={BladeLifter}
    durationInFrames={TOTAL}
    fps={30}
    width={1080}
    height={1920}
    defaultProps={{ from: 0, to: TOTAL, lang: "en" as const }}
  />
  <Composition
    id="BladeLifterHindi"
    component={BladeLifter}
    durationInFrames={TOTAL}
    fps={30}
    width={1080}
    height={1920}
    defaultProps={{ from: 0, to: TOTAL, lang: "hi" as const }}
  />
  </>
);
