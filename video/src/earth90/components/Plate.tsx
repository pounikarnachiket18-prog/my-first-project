import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";

/** Full-resolution Blender plate (public/earth/renders_full/<shot>/NNNN.jpg) with a soft screened bloom. */
export const Plate: React.FC<{ shot: string; frames: number; offset?: number; bloom?: number; filter?: string }> = ({
  shot, frames, offset = 0, bloom = 0.16, filter = "",
}) => {
  const f = useCurrentFrame();
  const src = Math.max(0, Math.min(frames - 1, offset + f));
  const file = staticFile(`earth/renders_full/${shot}/${String(src).padStart(4, "0")}.jpg`);
  const img: React.CSSProperties = { position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover" };
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Img src={file} style={{ ...img, filter }} />
      {bloom > 0 && <Img src={file} style={{ ...img, filter: `${filter} brightness(0.9) contrast(2.6) saturate(1.3) blur(30px)`, mixBlendMode: "screen", opacity: bloom }} />}
    </AbsoluteFill>
  );
};
