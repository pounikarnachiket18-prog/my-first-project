import React from "react";
import { Img, staticFile } from "remotion";

// JUST KNOW IT channel logo, top-left on every frame.
export const Logo: React.FC = () => (
  <Img
    src={staticFile("brand/justknowit-white.png")}
    style={{
      position: "absolute",
      left: 24,
      top: 34,
      width: 148,
      opacity: 0.92,
      filter: "drop-shadow(0 2px 4px rgba(0,0,0,0.6))",
    }}
  />
);
