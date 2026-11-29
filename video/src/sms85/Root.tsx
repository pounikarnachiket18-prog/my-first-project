import React from "react";
import { Composition } from "remotion";
import { Vertical85, Wide85 } from "./Formats";
import TL from "./timeline.json";
import { Warp85 } from "./Warp85";

const D = Math.round(TL.length * 30);
export const Root: React.FC = () => (
  <>
    <Composition id="Reel85" component={Warp85} durationInFrames={D} fps={30} width={1080} height={1920} defaultProps={{ captions: true }} />
    <Composition id="Reel85Vertical" component={Vertical85} durationInFrames={D} fps={30} width={1080} height={1920} />
    <Composition id="Reel85Wide" component={Wide85} durationInFrames={D} fps={30} width={1920} height={1080} />
  </>
);
