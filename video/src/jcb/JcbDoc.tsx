/**
 * JUST KNOW IT — "How to operate an excavator" (JCB).
 * Composites the Blender/Cycles frame sequence (public/jcb/frames) with:
 *  - instructional labels that track the 3D controls (anchors exported from Blender)
 *  - step chips (what the operator does -> what the machine does)
 *  - documentary grade: vignette, soft halation, film grain, drifting dust
 *  - JUST KNOW IT watermark on every frame, opening title, closing card.
 */
import React, { useEffect, useState } from "react";
import {
  AbsoluteFill,
  Img,
  continueRender,
  delayRender,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import anchorsJson from "../../public/jcb/anchors.json";

const FPS = 30;
const YELLOW = "#F4C400";
const BLACK = "#17191C";
const SILVER = "#AEB7BD";
type XY = [number, number];
const anchors = anchorsJson as Array<Record<string, XY>>;

// ------------------------------------------------------------------ fonts
const fontFaces = [
  ["JKI Display", "jcb/InterDisplay-Black.otf", "900"],
  ["JKI", "jcb/Inter-Bold.otf", "700"],
  ["JKI", "jcb/Inter-SemiBold.otf", "600"],
] as const;
const useFonts = () => {
  const [handle] = useState(() => delayRender("fonts"));
  useEffect(() => {
    Promise.all(
      fontFaces.map(([fam, src, w]) => {
        const f = new FontFace(fam, `url(${staticFile(src)})`, { weight: w });
        return f.load().then((ff) => (document as any).fonts.add(ff));
      }),
    ).then(() => continueRender(handle));
  }, [handle]);
};

// ------------------------------------------------------------------ timeline data
type Label = { t0: number; t1: number; a: string | string[]; title: string; sub?: string; side?: "l" | "r" };
const LABELS: Label[] = [
  { t0: 3.4, t1: 5.1, a: "lock", title: "SAFETY LOCK LEVER", sub: "Locks all hydraulic controls", side: "r" },
  { t0: 5.3, t1: 8.2, a: "ljoy", title: "LEFT CONTROL LEVER", sub: "Operated with the left hand", side: "r" },
  { t0: 8.5, t1: 11.7, a: "travel", title: "TRAVEL LEVERS", sub: "Operated by hand", side: "r" },
  { t0: 11.9, t1: 13.0, a: "pedal", title: "TRAVEL PEDALS", sub: "…or by foot", side: "r" },
  { t0: 13.6, t1: 17.8, a: ["footL", "footR"], title: "FOOTRESTS", sub: "No mechanical function", side: "r" },
  { t0: 18.6, t1: 19.95, a: "throttle", title: "THROTTLE DIAL", side: "l" },
  { t0: 20.05, t1: 22.3, a: "start", title: "START BUTTON", sub: "Keyless push-button start", side: "l" },
  { t0: 23.35, t1: 24.2, a: "boom", title: "BOOM", side: "r" },
  { t0: 24.3, t1: 25.2, a: "arm", title: "ARM", side: "r" },
  { t0: 25.3, t1: 26.7, a: "bucket", title: "BUCKET", side: "r" },
  { t0: 31.0, t1: 32.62, a: "start", title: "PRESS ONCE", sub: "Power on", side: "l" },
  { t0: 32.68, t1: 36.1, a: "start", title: "THEN HOLD 3–5 s", sub: "Until the engine fires", side: "l" },
  { t0: 39.5, t1: 42.0, a: "throttle", title: "TURN CLOCKWISE", sub: "To about halfway", side: "l" },
  { t0: 45.9, t1: 48.8, a: "lock", title: "ROTATE 90°", sub: "Safety lock → unlocked", side: "r" },
  { t0: 52.65, t1: 53.4, a: "ljoy", title: "PUSH LEFT", side: "r" },
  { t0: 59.05, t1: 60.05, a: "ljoy", title: "PULL BACK", side: "r" },
  { t0: 60.1, t1: 60.75, a: "arm", title: "ARM IN", side: "l" },
  { t0: 60.8, t1: 61.6, a: "ljoy", title: "PUSH FORWARD", side: "r" },
  { t0: 61.65, t1: 62.4, a: "arm", title: "ARM OUT", side: "l" },
  { t0: 77.35, t1: 79.8, a: "pedal", title: "PEDALS = LEVERS", sub: "Same functions, hands free", side: "r" },
  { t0: 81.15, t1: 82.55, a: "rjoy", title: "RIGHT CONTROL LEVER", side: "l" },
  { t0: 82.6, t1: 83.3, a: "rjoy", title: "PULL BACK", side: "l" },
  { t0: 83.5, t1: 85.8, a: "boom", title: "BOOM UP", side: "r" },
  { t0: 85.9, t1: 86.6, a: "rjoy", title: "PUSH FORWARD", side: "l" },
  { t0: 86.65, t1: 87.7, a: "boom", title: "BOOM DOWN", side: "r" },
  { t0: 87.75, t1: 88.6, a: "rjoy", title: "PUSH RIGHT", side: "l" },
  { t0: 88.7, t1: 89.55, a: "bucket", title: "DUMP", side: "l" },
  { t0: 89.75, t1: 90.75, a: "bucket", title: "CURL IN", side: "l" },
  { t0: 94.4, t1: 96.9, a: "display", title: "TRAVEL SPEED", sub: "Turtle = low speed", side: "l" },
  { t0: 97.4, t1: 100.6, a: "display", title: "RABBIT = HIGH SPEED", sub: "Tap the icon to switch", side: "l" },
];

type Chip = { t0: number; t1: number; input?: string; result: string };
const CHIPS: Chip[] = [
  { t0: 36.3, t1: 38.9, result: "ENGINE RUNNING" },
  { t0: 48.5, t1: 51.8, result: "CONTROLS UNLOCKED" },
  { t0: 53.1, t1: 55.2, input: "LEFT LEVER ◀", result: "CAB SWINGS LEFT" },
  { t0: 55.4, t1: 56.5, input: "LEFT LEVER ▶", result: "CAB SWINGS RIGHT" },
  { t0: 56.6, t1: 59.0, input: "SWING", result: "TRACKS STAY STILL" },
  { t0: 62.6, t1: 65.3, input: "LEFT LEVER", result: "◀ ▶ SWING  ·  ▲ ▼ ARM" },
  { t0: 66.4, t1: 69.3, input: "BOTH FORWARD", result: "TRAVEL AHEAD" },
  { t0: 69.7, t1: 71.9, input: "BOTH BACK", result: "REVERSE" },
  { t0: 72.2, t1: 74.2, input: "LEFT FORWARD", result: "TURN RIGHT" },
  { t0: 74.4, t1: 76.6, input: "RIGHT FORWARD", result: "TURN LEFT" },
  { t0: 91.2, t1: 94.0, input: "TURTLE MODE", result: "MOVING SLOWLY" },
  { t0: 102.8, t1: 105.4, result: "MASTERED THE BASICS YET?" },
];

const fade = (t: number, t0: number, t1: number, r = 0.22) =>
  Math.min(interpolate(t, [t0, t0 + r], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
    interpolate(t, [t1 - r, t1], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));

// ------------------------------------------------------------------ components
const Grain: React.FC<{ frame: number; size: number }> = ({ frame, size }) => (
  <AbsoluteFill style={{ mixBlendMode: "overlay", opacity: 0.16, pointerEvents: "none" }}>
    <svg width={size} height={size}>
      <filter id="g">
        <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={frame % 97} />
        <feColorMatrix type="saturate" values="0" />
      </filter>
      <rect width="100%" height="100%" filter="url(#g)" />
    </svg>
  </AbsoluteFill>
);

const Dust: React.FC<{ t: number; size: number; show: number }> = ({ t, size, show }) => {
  const motes = Array.from({ length: 26 }, (_, i) => {
    const sx = (Math.sin(i * 91.7) * 0.5 + 0.5) * size;
    const sy = (Math.sin(i * 47.3 + 1) * 0.5 + 0.5) * size;
    const x = (sx + t * (6 + (i % 5) * 3)) % size;
    const y = (sy + Math.sin(t * 0.4 + i) * 18 - t * (1 + (i % 3))) % size;
    const r = 1 + (i % 4) * 0.9;
    return <circle key={i} cx={x} cy={(y + size) % size} r={r} fill="#f1e6d2" opacity={0.12 + (i % 3) * 0.06} />;
  });
  return (
    <AbsoluteFill style={{ opacity: show, filter: "blur(1.2px)" }}>
      <svg width={size} height={size}>{motes}</svg>
    </AbsoluteFill>
  );
};

const LabelView: React.FC<{ l: Label; t: number; pts: XY[]; size: number }> = ({ l, t, pts, size }) => {
  const o = fade(t, l.t0, l.t1);
  if (o <= 0 || pts.length === 0) return null;
  const cx = (pts.reduce((s, p) => s + p[0], 0) / pts.length) * size;
  const cy = (pts.reduce((s, p) => s + p[1], 0) / pts.length) * size;
  const right = (l.side ?? "r") === "r" ? cx < size * 0.68 : cx < size * 0.32;
  const dx = right ? 1 : -1;
  // estimated box width (Inter Bold 30px + 2.5 tracking ≈ 23px/char; sub 21px ≈ 11.5px/char)
  const boxW = Math.max(l.title.length * 23.5, (l.sub ?? "").length * 11.8, l.title.startsWith("THEN HOLD") ? 240 : 0) + 36 + 5;
  const margin = 36;
  const exRaw = cx + dx * size * 0.12;
  const ex = right
    ? Math.max(60, Math.min(size - margin - 34 - boxW, exRaw))
    : Math.min(size - 60, Math.max(margin + 34 + boxW, exRaw));
  const ey = Math.max(150, Math.min(size - 140, cy - size * 0.1));
  const grow = interpolate(t, [l.t0, l.t0 + 0.35], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const lx = cx + (ex - cx) * grow;
  const ly = cy + (ey - cy) * grow;
  const holdP = l.title.startsWith("THEN HOLD")
    ? interpolate(t, [32.72, 35.9], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
    : null;
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <svg width={size} height={size} style={{ position: "absolute" }}>
        {pts.map((p, i) => (
          <g key={i}>
            <circle cx={p[0] * size} cy={p[1] * size} r={14 + 4 * Math.sin(t * 6)} fill="none" stroke={YELLOW} strokeWidth={2} opacity={0.55} />
            <circle cx={p[0] * size} cy={p[1] * size} r={5} fill={YELLOW} />
            <line x1={p[0] * size} y1={p[1] * size} x2={lx} y2={ly} stroke={YELLOW} strokeWidth={2} opacity={0.9} />
          </g>
        ))}
        <line x1={lx} y1={ly} x2={lx + dx * 26 * grow} y2={ly} stroke={YELLOW} strokeWidth={2} />
      </svg>
      <div
        style={{
          position: "absolute",
          top: ly - 30,
          left: right ? lx + 34 : undefined,
          right: right ? undefined : size - lx + 34,
          opacity: grow,
          transform: `translateX(${(1 - grow) * dx * -14}px)`,
          textAlign: right ? "left" : "right",
          maxWidth: size * 0.46,
        }}
      >
        <div
          style={{
            display: "inline-block",
            background: "rgba(23,25,28,0.82)",
            borderLeft: right ? `5px solid ${YELLOW}` : undefined,
            borderRight: right ? undefined : `5px solid ${YELLOW}`,
            padding: "10px 18px 11px",
            backdropFilter: "blur(6px)",
          }}
        >
          <div style={{ fontFamily: "JKI", fontWeight: 700, fontSize: 30, letterSpacing: 2.5, color: "#fff", whiteSpace: "nowrap" }}>
            {l.title}
          </div>
          {l.sub ? (
            <div style={{ fontFamily: "JKI", fontWeight: 600, fontSize: 21, color: SILVER, marginTop: 3, whiteSpace: "nowrap" }}>{l.sub}</div>
          ) : null}
          {holdP !== null ? (
            <div style={{ marginTop: 9, height: 6, width: 240, background: "rgba(255,255,255,0.18)" }}>
              <div style={{ height: 6, width: 240 * holdP, background: YELLOW }} />
            </div>
          ) : null}
        </div>
      </div>
    </AbsoluteFill>
  );
};

const ChipView: React.FC<{ c: Chip; t: number; size: number }> = ({ c, t, size }) => {
  const o = fade(t, c.t0, c.t1, 0.25);
  if (o <= 0) return null;
  const y = interpolate(o, [0, 1], [16, 0]);
  return (
    <div
      style={{
        position: "absolute",
        bottom: size * 0.075,
        width: "100%",
        display: "flex",
        justifyContent: "center",
        opacity: o,
        transform: `translateY(${y}px)`,
      }}
    >
      <div style={{ display: "flex", alignItems: "stretch", fontFamily: "JKI", fontWeight: 700, fontSize: 29, letterSpacing: 2 }}>
        {c.input ? (
          <div style={{ background: "rgba(23,25,28,0.85)", color: "#fff", padding: "12px 20px" }}>{c.input}</div>
        ) : null}
        <div style={{ background: YELLOW, color: BLACK, padding: "12px 22px" }}>{c.input ? "→ " : ""}{c.result}</div>
      </div>
    </div>
  );
};

const TapRing: React.FC<{ t: number; p?: XY; size: number }> = ({ t, p, size }) => {
  if (!p || t < 96.9 || t > 97.8) return null;
  const k = (t - 96.9) / 0.9;
  return (
    <svg width={size} height={size} style={{ position: "absolute" }}>
      <circle cx={p[0] * size - size * 0.05} cy={p[1] * size} r={10 + 70 * k} fill="none" stroke="#fff" strokeWidth={3} opacity={1 - k} />
      <circle cx={p[0] * size - size * 0.05} cy={p[1] * size} r={12} fill="#fff" opacity={0.5 * (1 - k)} />
    </svg>
  );
};

const Watermark: React.FC<{ size: number; o: number }> = ({ size, o }) => (
  <Img
    src={staticFile("jcb/logo_white.png")}
    style={{ position: "absolute", top: size * 0.035, left: size * 0.035, width: size * 0.13, opacity: 0.62 * o, filter: "drop-shadow(0 2px 6px rgba(0,0,0,0.6))" }}
  />
);

const Title: React.FC<{ t: number; size: number }> = ({ t, size }) => {
  const o = fade(t, 0.35, 3.0, 0.4);
  if (o <= 0) return null;
  const w = interpolate(t, [0.35, 1.1], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", left: size * 0.06, bottom: size * 0.09, opacity: o }}>
      <div style={{ width: 90 * w, height: 5, background: YELLOW, marginBottom: 16 }} />
      <div style={{ fontFamily: "JKI", fontWeight: 600, fontSize: 24, letterSpacing: 6, color: SILVER }}>JUST KNOW IT · ENGINEERING</div>
      <div style={{ fontFamily: "JKI Display", fontWeight: 900, fontSize: 64, color: "#fff", lineHeight: 1.02, marginTop: 8, textShadow: "0 3px 18px rgba(0,0,0,0.55)" }}>
        HOW TO OPERATE
        <br />
        AN EXCAVATOR
      </div>
    </div>
  );
};

const EndCard: React.FC<{ t: number; size: number }> = ({ t, size }) => {
  const o = interpolate(t, [105.6, 106.3], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  if (o <= 0) return null;
  const s = interpolate(t, [105.6, 107.8], [0.94, 1.0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: `rgba(10,11,13,${0.88 * o})`, justifyContent: "center", alignItems: "center" }}>
      <div style={{ opacity: o, transform: `scale(${s})`, display: "flex", flexDirection: "column", alignItems: "center" }}>
        <Img src={staticFile("jcb/logo_white.png")} style={{ width: size * 0.42 }} />
        <div style={{ width: 120, height: 4, background: YELLOW, margin: "26px 0 18px" }} />
        <div style={{ fontFamily: "JKI", fontWeight: 600, fontSize: 30, letterSpacing: 4, color: SILVER }}>CURIOSITY STARTS HERE.</div>
      </div>
    </AbsoluteFill>
  );
};

// exterior shots (for dust layer) — matches 'R' camera spaces in blender/anim.py, plus the bucket close-ups
const EXTERIOR: Array<[number, number]> = [
  [0, 3.1], [22.4, 28.1], [56.5, 59.0], [60.05, 60.75], [61.6, 62.4], [83.3, 85.85], [86.6, 87.7], [88.6, 90.8],
];

export const JcbDoc: React.FC = () => {
  useFonts();
  const frame = useCurrentFrame();
  const { width: size } = useVideoConfig();
  const t = frame / FPS;
  const fi = Math.min(frame, 3233);
  const an = anchors[fi] ?? {};
  const ext = EXTERIOR.some(([a, b]) => t >= a && t < b) ? 1 : 0;
  const wmO = interpolate(t, [105.4, 105.9], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const pad = String(fi).padStart(5, "0");
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Img
        src={staticFile(`jcb/frames/f_${pad}.jpg`)}
        style={{ width: size, height: size, filter: "contrast(1.05) saturate(1.06) brightness(1.02)" }}
      />
      {/* halation / warm bloom from highlights */}
      <Img
        src={staticFile(`jcb/frames/f_${pad}.jpg`)}
        style={{ position: "absolute", width: size, height: size, filter: "blur(18px) brightness(1.4) contrast(2.2) saturate(1.3)", mixBlendMode: "screen", opacity: 0.12 }}
      />
      <Dust t={t} size={size} show={ext * 0.9} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 46%, rgba(0,0,0,0) 52%, rgba(0,0,0,0.42) 100%)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(40,30,18,0.05), rgba(23,25,28,0.08))", mixBlendMode: "multiply" }} />
      {LABELS.map((l, i) => {
        const keys = Array.isArray(l.a) ? l.a : [l.a];
        const pts = keys.map((k) => an[k]).filter(Boolean) as XY[];
        return <LabelView key={i} l={l} t={t} pts={pts} size={size} />;
      })}
      <TapRing t={t} p={an["display"]} size={size} />
      {CHIPS.map((c, i) => (
        <ChipView key={i} c={c} t={t} size={size} />
      ))}
      <Title t={t} size={size} />
      <Watermark size={size} o={wmO} />
      <EndCard t={t} size={size} />
      <Grain frame={frame} size={size} />
    </AbsoluteFill>
  );
};
