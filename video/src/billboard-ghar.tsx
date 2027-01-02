import React from "react";
import { Composition, registerRoot } from "remotion";
import { BILLBOARD_GHAR_FRAMES, BillboardGhar } from "./BillboardGhar";

// Stand-alone entry: renders this film without loading the other videos' online fonts.
const Root: React.FC = () => (
  <Composition id="BillboardGhar" component={BillboardGhar} durationInFrames={BILLBOARD_GHAR_FRAMES} fps={30} width={1080} height={1920} defaultProps={{ closingLine: "", showLogo: true }} />
);

registerRoot(Root);
