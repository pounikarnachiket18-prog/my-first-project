import React from "react";
import { AbsoluteFill, Audio, Easing, Img, OffthreadVideo, interpolate, staticFile, useCurrentFrame } from "remotion";

// Billboard Ghar: the Blender picture, the sound mix, the channel logo and an optional closing line.
export const BILLBOARD_GHAR_FRAMES = 1746; // 58.2 s at 30 fps

export type BillboardGharProps = { closingLine: string; showLogo: boolean };

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const font = `@font-face{font-family:Mukta;font-weight:800;src:url(${staticFile("billboard-ghar/Mukta-ExtraBold.ttf")})}`;

export const BillboardGhar: React.FC<BillboardGharProps> = ({ closingLine, showLogo }) => {
  const frame = useCurrentFrame();
  const line = interpolate(frame, [1700, 1712], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const out = interpolate(frame, [1738, 1745], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <style>{font}</style>
      <OffthreadVideo muted src={staticFile("billboard-ghar/picture.mp4")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      <Audio src={staticFile("billboard-ghar/mix.m4a")} />
      {showLogo ? (
        <Img src={staticFile("billboard-ghar/logo.png")} style={{ position: "absolute", top: 96, left: 56, width: 210, opacity: 0.85, filter: "drop-shadow(0 2px 8px rgba(0,0,0,.45))" }} />
      ) : null}
      {closingLine ? (
        <div style={{ position: "absolute", top: 330, width: "100%", textAlign: "center", fontFamily: "Mukta", fontWeight: 800, fontSize: 82, lineHeight: 1.22, color: "#ffe9b8", whiteSpace: "pre-line", opacity: line, transform: `translateY(${(1 - line) * 24}px)`, textShadow: "0 4px 24px rgba(0,0,0,.6)" }}>
          {closingLine}
        </div>
      ) : null}
      <AbsoluteFill style={{ backgroundColor: "black", opacity: out }} />
    </AbsoluteFill>
  );
};
