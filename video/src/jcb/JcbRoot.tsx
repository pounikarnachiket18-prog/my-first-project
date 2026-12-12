import React from "react";
import { Composition } from "remotion";
import { JcbDocV5, V5_FRAMES } from "./JcbDocV5";
import { JcbDocV6, V6_FRAMES } from "./JcbDocV6";
import { JcbDocV7, V7_FRAMES } from "./JcbDocV7";
import { ThumbV7 } from "./ThumbV7";
import { JcbDoc } from "./JcbDoc";
import { JcbDocV2, JcbDocV3, V2_FRAMES, V3_FRAMES } from "./JcbDocV2";
import { JcbDocV4, V4_FRAMES } from "./JcbDocV4";

export const JcbRoot: React.FC = () => (
  <>
    <Composition id="JcbExcavator" component={JcbDoc} durationInFrames={3234} fps={30} width={1080} height={1080} />
    <Composition id="JcbDocumentaryV2" component={JcbDocV2} durationInFrames={V2_FRAMES} fps={30} width={1080} height={1080} />
    <Composition id="JcbDocumentaryV3" component={JcbDocV3} durationInFrames={V3_FRAMES} fps={30} width={1080} height={1080} />
    <Composition id="JcbDocumentaryV5" component={JcbDocV5} durationInFrames={V5_FRAMES} fps={30} width={1080} height={1080} />
    <Composition id="JcbDocumentaryV6" component={JcbDocV6} durationInFrames={V6_FRAMES} fps={30} width={1080} height={1080} />
    <Composition id="JcbDocumentaryV7" component={JcbDocV7} durationInFrames={V7_FRAMES} fps={30} width={1080} height={1080} />
    <Composition id="JcbThumbV7Short" component={ThumbV7} durationInFrames={1} fps={30} width={1080} height={1920} />
    <Composition id="JcbThumbV7Square" component={ThumbV7} durationInFrames={1} fps={30} width={1080} height={1080} />
    <Composition id="JcbDocumentaryV4" component={JcbDocV4} durationInFrames={V4_FRAMES} fps={30} width={1080} height={1080} />
  </>
);
