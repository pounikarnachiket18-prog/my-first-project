import React from "react";
import { Composition } from "remotion";
import { CampStove, CAMPSTOVE_FRAMES } from "./CampStove";

export const CampStoveRoot: React.FC = () => (
  <Composition id="CampStove" component={CampStove} durationInFrames={CAMPSTOVE_FRAMES} fps={30} width={1080} height={1920} />
);
