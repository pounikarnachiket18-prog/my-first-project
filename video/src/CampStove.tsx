import React from "react";
import {
  AbsoluteFill,
  Audio,
  Easing,
  interpolate,
  OffthreadVideo,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { continueRender, delayRender } from "remotion";

// Camp-stove reel: Blender plate (campstove/plate.mp4) + captions + sound design.
// Shot boundaries match campstove_reel/blender/shots.py (13 shots, 750 frames @ 30 fps).
// Fonts are bundled locally (public/campstove/*.otf) so rendering needs no network.

const fontFamily = "CampInter";
if (typeof document !== "undefined") {
  const handle = delayRender("load fonts", { timeoutInMilliseconds: 120000, retries: 2 });
  Promise.all(
    [
      ["Inter-ExtraBold.otf", "800"],
      ["Inter-Bold.otf", "700"],
    ].map(([f, w]) => new FontFace(fontFamily, `url(${staticFile(`campstove/${f}`)})`, { weight: w }).load()),
  )
    .then((faces) => {
      faces.forEach((ff) => document.fonts.add(ff));
      continueRender(handle);
    })
    .catch(() => continueRender(handle));
}

export const CAMPSTOVE_FRAMES = 750;

type Cap = { from: number; to: number; text: string };

// Captions: short, one idea each, placed on the shot they describe.
const CAPTIONS: Cap[] = [
  { from: 6, to: 72, text: "Two empty cans. One pair of scissors." },
  { from: 78, to: 148, text: "Cut the bottom off each can" },
  { from: 152, to: 208, text: "Poke a hole in the centre…" },
  { from: 212, to: 268, text: "…and a ring of pinholes round the rim" },
  { from: 272, to: 313, text: "Snip notches in the other half" },
  { from: 317, to: 358, text: "Press the two halves together" },
  { from: 362, to: 403, text: "Outdoors, on bare rock" },
  { from: 407, to: 448, text: "Add a splash of alcohol fuel" },
  { from: 452, to: 493, text: "Light the centre" },
  { from: 497, to: 540, text: "Heat boils the fuel inside" },
  { from: 542, to: 583, text: "Vapour rushes out of every pinhole…" },
  { from: 587, to: 628, text: "…and burns as blue jets" },
  { from: 632, to: 688, text: "Set a pot on a stand above it" },
  { from: 692, to: 748, text: "Boiling water from two empty cans" },
];

const Caption: React.FC<{ text: string; dur: number }> = ({ text, dur }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const words = text.split(" ");
  const out = interpolate(frame, [dur - 6, dur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", top: 1265 }}>
      <div
        style={{
          maxWidth: 900,
          textAlign: "center",
          fontFamily,
          fontWeight: 800,
          fontSize: 62,
          lineHeight: 1.18,
          color: "white",
          opacity: out,
          textShadow: "0 3px 0 rgba(0,0,0,0.55), 0 0 18px rgba(0,0,0,0.55), 0 0 4px rgba(0,0,0,0.8)",
          letterSpacing: -0.5,
        }}
      >
        {words.map((w, i) => {
          const s = spring({ frame: frame - i * 2.2, fps, config: { damping: 14, stiffness: 180, mass: 0.6 } });
          return (
            <span
              key={i}
              style={{
                display: "inline-block",
                marginRight: 16,
                opacity: interpolate(s, [0, 0.4], [0, 1], { extrapolateRight: "clamp" }),
                transform: `translateY(${(1 - s) * 22}px) scale(${0.86 + 0.14 * s})`,
              }}
            >
              {w}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

const SafetyNote: React.FC = () => {
  const frame = useCurrentFrame();
  const o = interpolate(frame, [0, 12], [0, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 150 }}>
      <div
        style={{
          fontFamily,
          fontWeight: 700,
          fontSize: 27,
          color: "rgba(255,255,255,0.92)",
          background: "rgba(0,0,0,0.38)",
          padding: "10px 22px",
          borderRadius: 14,
          opacity: o,
          textAlign: "center",
          maxWidth: 900,
        }}
      >
        Burn it outdoors only, on bare rock, away from tents and dry grass. Let it cool fully before refuelling.
      </div>
    </AbsoluteFill>
  );
};

export const CampStove: React.FC = () => (
  <AbsoluteFill style={{ background: "#000" }}>
    <OffthreadVideo src={staticFile("campstove/plate.mp4")} muted />
    {CAPTIONS.map((c, i) => (
      <Sequence key={i} from={c.from} durationInFrames={c.to - c.from}>
        <Caption text={c.text} dur={c.to - c.from} />
      </Sequence>
    ))}
    <Sequence from={600} durationInFrames={150}>
      <SafetyNote />
    </Sequence>
    <Audio src={staticFile("campstove/sfx.wav")} />
  </AbsoluteFill>
);
