// Stand-alone entry for the Indian Railways side-buffer video, so it can be
// rendered without loading the other compositions' web fonts:
//   npx remotion render src/railbuffer/index.ts RailBuffer out/railbuffer.mp4
import React from "react";
import { Composition, registerRoot } from "remotion";
import { RailBuffer } from "./RailBuffer";
import { T } from "./timeline";
import { ChannelOutro, OUTRO_LEN } from "./ChannelOutro";
import { RailBuffer40 } from "./RailBuffer40";
import { D40 } from "./cut40";
import { RailBuffer60 } from "./RailBuffer60";
import { D60 } from "./cut60";

const RailRoot: React.FC = () =>
  React.createElement(
    React.Fragment,
    null,
    React.createElement(Composition, { id: "RailBuffer", component: RailBuffer, durationInFrames: T.total, fps: 30, width: 1080, height: 1920 }),
    // premium native 40 s cut (src/railbuffer/cut40.ts)
    React.createElement(Composition, { id: "RailBuffer40", component: RailBuffer40, durationInFrames: D40, fps: 30, width: 1080, height: 1920 }),
    // 56 s cut: cold-open hook + time-warped 40 s cut + takeaway (src/railbuffer/cut60.ts)
    React.createElement(Composition, { id: "RailBuffer60", component: RailBuffer60, durationInFrames: D60, fps: 30, width: 1080, height: 1920 }),
    // end card of the 40 s cut (tools/railbuffer_short.py)
    React.createElement(Composition, { id: "ChannelOutro", component: ChannelOutro, durationInFrames: OUTRO_LEN, fps: 30, width: 1080, height: 1920 }),
  );

registerRoot(RailRoot);
