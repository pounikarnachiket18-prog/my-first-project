import React from "react";
import { Composition } from "remotion";
import { JcbDoc } from "./JcbDoc";
import { JcbDocV2, V2_FRAMES } from "./JcbDocV2";

export const JcbRoot: React.FC = () => (
  <>
    <Composition id="JcbExcavator" component={JcbDoc} durationInFrames={3234} fps={30} width={1080} height={1080} />
    <Composition id="JcbDocumentaryV2" component={JcbDocV2} durationInFrames={V2_FRAMES} fps={30} width={1080} height={1080} />
  </>
);
