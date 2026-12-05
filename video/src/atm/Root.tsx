import React from "react";
import { Composition } from "remotion";
import { ATMScene01 } from "./Scene01";

/** JUST KNOW IT — ATM documentary. Own entry point (local fonts only, no network). */
export const ATMRoot: React.FC = () => (
  <>
    <Composition id="ATM-S01-Preview" component={ATMScene01} durationInFrames={240} fps={30} width={1920} height={1080} />
  </>
);
