import React from "react";
import { Composition } from "remotion";
import { Main, MainProps } from "./Main";

import { EDIT_FRAMES } from "./edl";

// Length follows the cut list (production/edl.json): the 16 Dec re-cut with the slower road
// closure and bend, then the 9 s timelapse.
export const FPS = 30;
export const DURATION = EDIT_FRAMES;

export const Root: React.FC = () => (
  <>
    <Composition<any, MainProps>
      id="Preview"
      component={Main}
      durationInFrames={DURATION}
      fps={FPS}
      width={720}
      height={1280}
      defaultProps={{ plate: "plates/plate_preview.mp4", sfx: true }}
    />
    <Composition<any, MainProps>
      id="Final"
      component={Main}
      durationInFrames={DURATION}
      fps={FPS}
      width={720}
      height={1280}
      defaultProps={{ plate: "plates/plate_final.mp4", sfx: true }}
    />
  </>
);
