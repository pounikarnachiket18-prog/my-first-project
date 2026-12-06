import React from "react";
import { Composition } from "remotion";
import { JcbDoc } from "./JcbDoc";

export const JcbRoot: React.FC = () => (
  <Composition id="JcbExcavator" component={JcbDoc} durationInFrames={3234} fps={30} width={1080} height={1080} />
);
