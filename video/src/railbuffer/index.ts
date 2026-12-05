// Stand-alone entry for the Indian Railways side-buffer video, so it can be
// rendered without loading the other compositions' web fonts:
//   npx remotion render src/railbuffer/index.ts RailBuffer out/railbuffer.mp4
import React from "react";
import { Composition, registerRoot } from "remotion";
import { RailBuffer } from "./RailBuffer";
import { T } from "./timeline";

const RailRoot: React.FC = () =>
  React.createElement(Composition, { id: "RailBuffer", component: RailBuffer, durationInFrames: T.total, fps: 30, width: 1080, height: 1920 });

registerRoot(RailRoot);
