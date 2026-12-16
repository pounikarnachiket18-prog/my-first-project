import React from "react";
import { interpolate, random, useCurrentFrame } from "remotion";
import { srcFrame } from "../edl";

// 8.80-9.47 s: tape-rewind texture over the reverse montage (scan lines + a tracking band).
export const REWIND_FROM = Math.round(srcFrame(264)!);
export const REWIND_TO = Math.round(srcFrame(285)!);

export const rewindAmount = (frame: number) =>
  interpolate(frame, [REWIND_FROM, REWIND_FROM + 2, REWIND_TO - 3, REWIND_TO], [0, 1, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

export const RewindFX: React.FC = () => {
  const frame = useCurrentFrame();
  const k = rewindAmount(frame);
  if (k <= 0) return null;
  const bandY = (1 - ((frame - REWIND_FROM) / (REWIND_TO - REWIND_FROM))) * 1280;
  return (
    <div style={{ position: "absolute", inset: 0, opacity: k, pointerEvents: "none" }}>
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "repeating-linear-gradient(0deg, rgba(0,0,0,0.18) 0px, rgba(0,0,0,0.18) 1px, transparent 1px, transparent 4px)",
        }}
      />
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: bandY - 40,
          height: 80,
          background: "linear-gradient(180deg, transparent, rgba(255,255,255,0.16), transparent)",
          transform: `translateX(${(random(`rw${frame}`) - 0.5) * 16}px)`,
        }}
      />
    </div>
  );
};
