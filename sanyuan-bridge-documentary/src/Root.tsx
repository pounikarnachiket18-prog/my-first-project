import React from "react";
import { Composition } from "remotion";
import { Main, MainProps } from "./Main";

// 63.934 s of original audio at 30 fps (plate frames 0-1913), then the 9 s timelapse (S15,
// plate frames 1914-2183) that runs after the narration has finished.
export const FPS = 30;
export const DURATION = 2184;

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
