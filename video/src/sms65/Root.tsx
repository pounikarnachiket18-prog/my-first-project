import React from "react";
import { Composition } from "remotion";
import { Final60 } from "./Final60";
import TL from "./timeline.json";

export const Root: React.FC = () => <Composition id="Reel65" component={Final60} durationInFrames={Math.round(TL.length * 30)} fps={30} width={1080} height={1920} />;
