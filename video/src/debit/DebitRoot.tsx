import React from "react";
import { Composition } from "remotion";
import { DebitCard } from "./DebitCard";
import { TOTAL } from "./timeline";

export const DebitRoot: React.FC = () => (
  <>
    <Composition id="DebitCard" component={DebitCard} durationInFrames={TOTAL} fps={30} width={1080} height={1920} defaultProps={{ audio: true }} />
    <Composition id="DebitCardSilent" component={DebitCard} durationInFrames={TOTAL} fps={30} width={1080} height={1920} defaultProps={{ audio: false }} />
  </>
);
