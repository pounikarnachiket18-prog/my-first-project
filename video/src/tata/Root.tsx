import React from "react";
import { Composition } from "remotion";
import { TataDualTires, TATA_TOTAL } from "./TataDualTires";

// Separate entry (src/tata/index.ts) so this reel only loads local fonts.
export const TataRoot: React.FC = () => (
  <Composition id="TataDualTires" component={TataDualTires} durationInFrames={TATA_TOTAL} fps={30} width={1080} height={1920} defaultProps={{ vo: "tata/vo.wav" }} />
);
