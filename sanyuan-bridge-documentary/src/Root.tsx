import React from "react";
import { Composition } from "remotion";
import { Main, MainProps } from "./Main";

// 63.934 s of original audio at 30 fps; the plate has 1914 frames and holds its last frame.
export const FPS = 30;
export const DURATION = 1918;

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
