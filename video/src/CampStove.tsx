import React from "react";
import {
  AbsoluteFill,
  Audio,
  Easing,
  Img,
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

const STORY = 750; // Blender plate length (13 shots)
const END = 75; // JUST KNOW IT logo end card
export const CAMPSTOVE_FRAMES = STORY + END;

const BRAND_RED = "#c0010f";
const BRAND_RED_HOT = "#ff2d3a";
const LOGO = "campstove/logo/justknowit-white.png";
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const smooth = (a: number, b: number, x: number) => {
  const t = clamp((x - a) / (b - a));
  return t * t * (3 - 2 * t);
};
const easeOut = (t: number) => 1 - Math.pow(1 - clamp(t), 3);

type Cap = { from: number; to: number; text: string };

// Captions: short, one idea each, placed on the shot they describe.
const CAPTIONS: Cap[] = [
  { from: 30, to: 73, text: "Two empty cans. One pair of scissors." },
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
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 120 }}>
      <div
        style={{
          fontFamily,
          fontWeight: 700,
          fontSize: 34,
          lineHeight: 1.3,
          color: "rgba(255,255,255,0.95)",
          background: "rgba(0,0,0,0.45)",
          padding: "14px 26px",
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

/** Warm filmic grade over the plate: lifted warmth, gentle contrast, vignette, grain. */
const Grade: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <>
      <AbsoluteFill style={{ background: "rgba(255,190,110,0.06)", mixBlendMode: "soft-light" }} />
      <AbsoluteFill
        style={{
          background: "radial-gradient(ellipse 85% 70% at 50% 48%, rgba(0,0,0,0) 62%, rgba(10,6,2,0.14) 100%)",
        }}
      />
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(0,0,0,0.18) 0%, rgba(0,0,0,0) 12%, rgba(0,0,0,0) 80%, rgba(0,0,0,0.22) 100%)",
        }}
      />
      <AbsoluteFill style={{ opacity: 0.08, mixBlendMode: "overlay" }}>
        <svg width="1080" height="1920">
          <filter id="grain">
            <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed={frame % 97} />
            <feColorMatrix type="saturate" values="0" />
          </filter>
          <rect width="1080" height="1920" filter="url(#grain)" />
        </svg>
      </AbsoluteFill>
    </>
  );
};

/** Channel logo, top-left, on every story frame. */
const LogoBug: React.FC = () => {
  const frame = useCurrentFrame();
  const o = easeOut((frame - 2) / 15);
  return (
    <Img
      src={staticFile(LOGO)}
      style={{
        position: "absolute",
        left: 56,
        top: 88,
        height: 112,
        opacity: 0.92 * o,
        filter: "drop-shadow(0 2px 10px rgba(0,0,0,0.65))",
      }}
    />
  );
};

/** Cold open: "A JUST KNOW IT DOCUMENTARY" + title. */
const ColdOpen: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / 30;
  const a = smooth(0.1, 0.55, t) * (1 - smooth(1.9, 2.35, t));
  const bar = easeOut((t - 0.1) / 0.6);
  const ttl = easeOut((t - 0.4) / 0.6);
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 330, textAlign: "center", opacity: a }}>
      <div style={{ width: 140 * bar, height: 4, background: BRAND_RED_HOT, margin: "0 auto 22px", boxShadow: `0 0 18px ${BRAND_RED_HOT}` }} />
      <div style={{ fontFamily, fontWeight: 700, fontSize: 28, letterSpacing: 11, color: "rgba(255,255,255,0.92)", textShadow: "0 2px 16px rgba(0,0,0,0.85)" }}>
        A JUST KNOW IT DOCUMENTARY
      </div>
      <div
        style={{
          fontFamily,
          fontWeight: 800,
          fontSize: 92,
          letterSpacing: 2,
          color: "#fff",
          marginTop: 14,
          opacity: ttl,
          transform: `translateY(${(1 - ttl) * 16}px)`,
          textShadow: "0 4px 26px rgba(0,0,0,0.75)",
        }}
      >
        THE CAN STOVE
      </div>
    </div>
  );
};

/** Chapter tag under the logo: red bar + number + title. */
const Chapter: React.FC<{ n: string; title: string; dur: number }> = ({ n, title, dur }) => {
  const frame = useCurrentFrame();
  const a = 1 - smooth(dur - 10, dur, frame);
  const bar = easeOut(frame / 12);
  const txt = easeOut((frame - 4) / 15);
  return (
    <div style={{ position: "absolute", left: 64, top: 245, display: "flex", alignItems: "center", gap: 18, opacity: a }}>
      <div style={{ width: 6, height: 62 * bar, background: BRAND_RED_HOT, boxShadow: `0 0 16px ${BRAND_RED_HOT}aa`, borderRadius: 2 }} />
      <div style={{ opacity: txt, transform: `translateX(${(1 - txt) * -18}px)`, textShadow: "0 2px 14px rgba(0,0,0,0.85)" }}>
        <div style={{ fontFamily, fontSize: 22, fontWeight: 700, letterSpacing: 6, color: BRAND_RED_HOT }}>CHAPTER {n}</div>
        <div style={{ fontFamily, fontSize: 40, fontWeight: 800, letterSpacing: 1, color: "#ffffff", marginTop: 2 }}>{title}</div>
      </div>
    </div>
  );
};

/** End card: red light streak, then the channel logo resolves out of a red glow. */
const EndCard: React.FC = () => {
  const frame = useCurrentFrame();
  const u = frame / 30;
  const streak = easeOut(u / 0.45);
  const streakFade = 1 - smooth(0.45, 0.9, u);
  const glow = smooth(0.2, 1.1, u);
  const logo = easeOut((u - 0.28) / 0.7);
  const tag = smooth(0.95, 1.4, u);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill
        style={{
          opacity: glow,
          background: `radial-gradient(ellipse 70% 38% at 50% 47%, ${BRAND_RED}cc 0%, ${BRAND_RED}44 38%, rgba(0,0,0,0) 72%)`,
        }}
      />
      <div
        style={{
          position: "absolute",
          top: 905,
          left: 540 - 560 * streak,
          width: 1120 * streak,
          height: 6,
          opacity: streakFade,
          background: `linear-gradient(90deg, rgba(255,45,58,0) 0%, ${BRAND_RED_HOT} 25%, #ffffff 50%, ${BRAND_RED_HOT} 75%, rgba(255,45,58,0) 100%)`,
          boxShadow: `0 0 40px 10px ${BRAND_RED_HOT}88`,
        }}
      />
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 700,
          display: "flex",
          justifyContent: "center",
          opacity: logo,
          transform: `scale(${1.08 - 0.08 * logo})`,
          filter: `blur(${(1 - logo) * 14}px) drop-shadow(0 0 30px ${BRAND_RED_HOT}66)`,
        }}
      >
        <Img src={staticFile(LOGO)} style={{ width: 660 }} />
      </div>
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 1035,
          textAlign: "center",
          fontFamily,
          fontWeight: 700,
          fontSize: 44,
          letterSpacing: 2,
          color: "rgba(255,255,255,0.92)",
          opacity: tag,
          transform: `translateY(${(1 - tag) * 14}px)`,
        }}
      >
        Curiosity starts here.
      </div>
    </AbsoluteFill>
  );
};

const CHAPTERS = [
  { from: 78, to: 150, n: "01", title: "THE BUILD" },
  { from: 362, to: 430, n: "02", title: "THE BURN" },
  { from: 497, to: 570, n: "03", title: "THE SCIENCE" },
  { from: 632, to: 700, n: "04", title: "THE BOIL" },
];

export const CampStove: React.FC = () => (
  <AbsoluteFill style={{ background: "#000" }}>
    <Sequence from={0} durationInFrames={STORY}>
      <AbsoluteFill style={{ filter: "saturate(1.22) contrast(1.04) brightness(1.08)" }}>
        <OffthreadVideo src={staticFile("campstove/plate.mp4")} muted />
      </AbsoluteFill>
      <Grade />
      <LogoBug />
      <Sequence from={0} durationInFrames={80}>
        <ColdOpen />
      </Sequence>
      {CHAPTERS.map((c, i) => (
        <Sequence key={i} from={c.from} durationInFrames={c.to - c.from}>
          <Chapter n={c.n} title={c.title} dur={c.to - c.from} />
        </Sequence>
      ))}
      {CAPTIONS.map((c, i) => (
        <Sequence key={`c${i}`} from={c.from} durationInFrames={c.to - c.from}>
          <Caption text={c.text} dur={c.to - c.from} />
        </Sequence>
      ))}
      <Sequence from={600} durationInFrames={150}>
        <SafetyNote />
      </Sequence>
    </Sequence>
    <Sequence from={STORY} durationInFrames={END}>
      <EndCard />
    </Sequence>
    <Audio src={staticFile("campstove/sfx.wav")} />
  </AbsoluteFill>
);
