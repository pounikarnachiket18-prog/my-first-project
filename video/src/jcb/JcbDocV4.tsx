/**
 * JUST KNOW IT — JCB excavator, v4: the reference video's shots, camera angles, order and timing
 * (blender/anim.py, 105.8 s), re-rendered with the v3 scene: colour-coded controls, Ganpati Bappa idol +
 * retro radio on the dashboard, Just KnowIt badge on the boom.  Graphics: the mindset-mode kinetic layer.
 * After the last shot: safety disclaimer card + end card (follow click).
 */
import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import anchorsJson from "../../public/jcb4/anchors.json";
import { Chip, Dust, KChip, KLabel, Label, Watermark, fade } from "./JcbDocV2";
import { CardBg, EndCardK, K, Pixel, Pop, Run, Typed, usePoppins } from "./KineticJcb";

const FPS = 30;
const LAST_SHOT = 3233; // last rendered frame (107.8 s timeline; the reference ends at 105.8 s)
const OUTRO = 105.8;
const DISC0 = OUTRO, DISC1 = OUTRO + 4.3;
const END0 = DISC1 - 0.1, END1 = END0 + 3.6;
export const V4_FRAMES = Math.round(END1 * FPS);
type XY = [number, number];
const anchors = anchorsJson as Array<Record<string, XY>>;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// IDENTIFY: same moments as the reference, numbered like a checklist
const LABELS: Label[] = [
  { t0: 3.4, t1: 5.1, a: "lock", n: 1, title: "SAFETY LOCK LEVER", sub: "Locks the hydraulic controls", side: "r" },
  { t0: 5.3, t1: 8.2, a: "ljoy", n: 2, title: "LEFT CONTROL LEVER", sub: "Left hand", side: "r" },
  { t0: 8.5, t1: 11.7, a: "travel", n: 3, title: "TRAVEL LEVERS", sub: "By hand", side: "r" },
  { t0: 11.9, t1: 13.0, a: "pedal", n: 4, title: "TRAVEL PEDALS", sub: "…or by foot", side: "r" },
  { t0: 13.6, t1: 17.8, a: ["footL", "footR"], n: 5, title: "FOOTRESTS", sub: "No mechanical function", side: "r" },
  { t0: 18.6, t1: 19.95, a: "throttle", n: 6, title: "THROTTLE DIAL", sub: "Engine speed", side: "l" },
  { t0: 20.05, t1: 22.3, a: "start", n: 7, title: "START BUTTON", sub: "Keyless push-button start", side: "l" },
  { t0: 23.35, t1: 24.2, a: "boom", title: "BOOM", side: "r" },
  { t0: 24.3, t1: 25.2, a: "arm", title: "ARM", side: "r" },
  { t0: 25.3, t1: 26.7, a: "bucket", title: "BUCKET", side: "r" },
  { t0: 31.0, t1: 32.62, a: "start", title: "PRESS ONCE", sub: "Power on", side: "l" },
  { t0: 32.68, t1: 36.1, a: "start", title: "THEN HOLD 3–5 S", sub: "Until the engine fires", side: "l" },
  { t0: 39.5, t1: 42.0, a: "throttle", title: "TURN CLOCKWISE", sub: "To about halfway", side: "l" },
  { t0: 45.9, t1: 48.8, a: "lock", title: "ROTATE 90°", sub: "Safety lock → unlocked", side: "r" },
  { t0: 52.65, t1: 53.4, a: "ljoy", title: "PUSH LEFT", side: "r" },
  { t0: 59.05, t1: 60.05, a: "ljoy", title: "PULL BACK", side: "r" },
  { t0: 60.1, t1: 60.75, a: "arm", title: "ARM IN", side: "l" },
  { t0: 60.8, t1: 61.6, a: "ljoy", title: "PUSH FORWARD", side: "r" },
  { t0: 61.65, t1: 62.4, a: "arm", title: "ARM OUT", side: "l" },
  { t0: 66.0, t1: 69.0, a: "ganpati", title: "GANPATI BAPPA", sub: "On the dashboard", side: "l" },
  { t0: 77.35, t1: 79.8, a: "pedal", title: "PEDALS = LEVERS", sub: "Same functions, hands free", side: "r" },
  { t0: 81.15, t1: 82.55, a: "rjoy", n: 8, title: "RIGHT CONTROL LEVER", side: "l" },
  { t0: 82.6, t1: 83.3, a: "rjoy", title: "PULL BACK", side: "l" },
  { t0: 83.5, t1: 85.8, a: "boom", title: "BOOM UP", side: "r" },
  { t0: 85.9, t1: 86.6, a: "rjoy", title: "PUSH FORWARD", side: "l" },
  { t0: 86.65, t1: 87.7, a: "boom", title: "BOOM DOWN", side: "r" },
  { t0: 87.75, t1: 88.6, a: "rjoy", title: "PUSH RIGHT", side: "l" },
  { t0: 88.7, t1: 89.55, a: "bucket", title: "DUMP", side: "l" },
  { t0: 89.75, t1: 90.75, a: "bucket", title: "CURL IN", side: "l" },
  { t0: 94.4, t1: 96.9, a: "display", title: "TURTLE", sub: "Low travel speed", side: "l" },
  { t0: 97.4, t1: 100.6, a: "display", title: "RABBIT", sub: "High travel speed · tap to switch", side: "l" },
];

// DEMONSTRATE -> RESULT
const CHIPS: Chip[] = [
  { t0: 36.3, t1: 38.9, result: "ENGINE RUNNING" },
  { t0: 48.5, t1: 51.8, result: "CONTROLS UNLOCKED" },
  { t0: 53.1, t1: 55.2, input: "LEFT LEVER ◀", result: "SWINGS LEFT" },
  { t0: 55.4, t1: 56.5, input: "LEFT LEVER ▶", result: "SWINGS RIGHT" },
  { t0: 62.6, t1: 65.3, input: "LEFT LEVER", result: "SWING + ARM" },
  { t0: 66.4, t1: 69.3, input: "BOTH FORWARD", result: "TRAVEL AHEAD" },
  { t0: 69.7, t1: 71.9, input: "BOTH BACK", result: "REVERSE" },
  { t0: 72.2, t1: 74.2, input: "LEFT FORWARD", result: "TURN RIGHT" },
  { t0: 74.4, t1: 76.6, input: "RIGHT FORWARD", result: "TURN LEFT" },
];

// REMEMBER: kinetic cards
type KC = { t0: number; t1: number; tone: "light" | "dark"; top?: number; bottom?: number; h: number; size: number; lines: Run[][] };
const CARDS: KC[] = [
  { t0: 43.5, t1: 45.35, tone: "dark", top: 90, h: 200, size: 56, lines: [[{ t: "ready to dig?" }], [{ t: "not " }, { t: "yet.", hl: "box" }]] },
  { t0: 56.6, t1: 59.0, tone: "light", bottom: 70, h: 200, size: 56, lines: [[{ t: "only the " }, { t: "top", hl: "box" }, { t: " turns." }], [{ t: "tracks stay " }, { t: "still", hl: "circle" }]] },
  { t0: 102.6, t1: 105.7, tone: "light", bottom: 80, h: 200, size: 56, lines: [[{ t: "mastered the" }], [{ t: "basics " }, { t: "yet?", hl: "circle" }]] },
];

const KCard: React.FC<{ c: KC; t: number }> = ({ c, t }) => {
  const o = fade(t, c.t0, c.t1, 0.2);
  if (o <= 0) return null;
  const p = interpolate(t, [c.t0, c.t0 + 0.25], [0.7, 1], { ...clamp, easing: (x) => 1 + 2.2 * Math.pow(x - 1, 3) + 1.2 * Math.pow(x - 1, 2) });
  return (
    <div style={{ position: "absolute", left: 70, right: 70, top: c.top, bottom: c.bottom, height: c.h, opacity: o, transform: `scale(${p})`, borderRadius: 26, overflow: "hidden", boxShadow: "0 18px 44px rgba(0,0,0,0.4)", background: c.tone === "light" ? "rgba(240,240,243,0.97)" : "rgba(20,20,24,0.94)" }}>
      <Typed lines={c.lines} start={Math.round(c.t0 * FPS) + 4} size={c.size} y={(c.h - c.lines.length * c.size * 1.16) / 2 + 4} color={c.tone === "light" ? K.ink : "#fff"} cps={26} />
    </div>
  );
};

const Hero: React.FC<{ t: number }> = ({ t }) => {
  if (t > 3.1) return null;
  return (
    <AbsoluteFill style={{ opacity: interpolate(t, [2.8, 3.1], [1, 0], clamp) }}>
      <Typed lines={[[{ t: "how to operate" }], [{ t: "an " }, { t: "excavator.", hl: "box" }]]} start={6} size={78} y={60} color="#fff" shadow cps={24} cursorUntil={88} />
    </AbsoluteFill>
  );
};

const HoldBar: React.FC<{ t: number }> = ({ t }) => {
  const o = fade(t, 32.68, 36.1, 0.2);
  if (o <= 0) return null;
  const p = interpolate(t, [32.72, 35.9], [0, 1], clamp);
  const secs = Math.min(5, Math.floor(p * 5) + 1);
  return (
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 80, display: "flex", justifyContent: "center", opacity: o }}>
      <div style={{ background: "rgba(20,20,24,0.9)", borderRadius: 16, padding: "14px 22px 12px", display: "flex", alignItems: "center", gap: 18 }}>
        <div style={{ fontFamily: K.font, fontWeight: 800, fontSize: 34, color: "#fff", paddingTop: 4 }}>hold</div>
        <div style={{ display: "flex", gap: 8 }}>
          {[0, 1, 2, 3, 4].map((i) => (
            <div key={i} style={{ width: 40, height: 40, borderRadius: 6, background: i < secs ? K.red : "rgba(255,255,255,0.16)", boxShadow: i < secs ? "0 4px 0 rgba(120,10,0,0.55)" : undefined }} />
          ))}
        </div>
        <div style={{ fontFamily: K.font, fontWeight: 800, fontSize: 34, color: K.red, paddingTop: 4, minWidth: 60 }}>{secs}s</div>
      </div>
    </div>
  );
};

const Slow: React.FC<{ t: number }> = ({ t }) => {
  const a = 90.9, b = 93.9;
  if (t < a || t > b) return null;
  const f0 = Math.round(a * FPS);
  return (
    <div style={{ position: "absolute", left: 200, right: 200, top: 60, height: 300, opacity: fade(t, a, b, 0.2), borderRadius: 26, background: "rgba(20,20,24,0.94)", boxShadow: "0 18px 44px rgba(0,0,0,0.45)", overflow: "hidden" }}>
      <Pop at={f0 + 2} ox={340} oy={90}>
        <Pixel name="turtle" px={9} x={340} y={90} bob={3} />
      </Pop>
      <Typed lines={[[{ t: "moving too " }, { t: "slow?", hl: "box" }]]} start={f0 + 8} size={58} y={170} color="#fff" cps={22} />
    </div>
  );
};

const Speed: React.FC<{ t: number }> = ({ t }) => {
  if (t < 94.4 || t > 100.6) return null;
  const rabbit = t >= 97.4;
  const t0 = rabbit ? 97.4 : 94.4;
  const p = interpolate(t, [t0, t0 + 0.25], [0.4, 1], { ...clamp, easing: (x) => 1 + 2.2 * Math.pow(x - 1, 3) + 1.2 * Math.pow(x - 1, 2) });
  const word = rabbit ? "high speed" : "low speed";
  const n = Math.max(0, Math.floor((t - t0 - 0.15) * 26));
  return (
    <div style={{ position: "absolute", right: 50, top: 50, opacity: fade(t, 94.4, 100.6, 0.25), width: 300, height: 250, background: "rgba(240,240,243,0.97)", borderRadius: 24, boxShadow: "0 14px 36px rgba(0,0,0,0.4)" }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: 300, height: 170, transform: `scale(${p})` }}>
        <Pixel name={rabbit ? "rabbit" : "turtle"} px={rabbit ? 11 : 10} x={150} y={92} bob={4} />
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 180, textAlign: "center", fontFamily: K.font, fontWeight: 800, fontSize: 40, color: K.ink }}>
        <span style={{ background: rabbit ? K.red : "transparent", color: rabbit ? "#fff" : K.ink, padding: "2px 12px 0", borderRadius: 6 }}>{word.slice(0, n)}</span>
      </div>
    </div>
  );
};

const TapRing: React.FC<{ t: number; p?: XY }> = ({ t, p }) => {
  if (!p || t < 96.9 || t > 97.8) return null;
  const k = (t - 96.9) / 0.9;
  return (
    <svg width={1080} height={1080} style={{ position: "absolute" }}>
      <circle cx={p[0] * 1080 - 54} cy={p[1] * 1080} r={10 + 70 * k} fill="none" stroke={K.red} strokeWidth={4} opacity={1 - k} />
      <circle cx={p[0] * 1080 - 54} cy={p[1] * 1080} r={12} fill={K.red} opacity={0.6 * (1 - k)} />
    </svg>
  );
};

const Disclaimer: React.FC<{ t: number }> = ({ t }) => {
  const o = fade(t, DISC0, DISC1, 0.3);
  if (o <= 0) return null;
  const f0 = Math.round(DISC0 * FPS);
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <CardBg tone="dark" />
      <Typed lines={[[{ t: "this video is an" }], [{ t: "introduction," }], [{ t: "not " }, { t: "training.", hl: "box" }]]} start={f0 + 6} size={74} y={170} color="#fff" cps={30} />
      <div style={{ position: "absolute", left: 110, right: 110, top: 520, textAlign: "center", fontFamily: K.font, fontWeight: 600, fontSize: 30, lineHeight: 1.45, color: "#C9CBD1", opacity: interpolate(t, [DISC0 + 1.5, DISC0 + 1.9], [0, 1], clamp) }}>
        Learn with a qualified instructor and follow your machine's JCB operator's manual.
        <div style={{ marginTop: 18, fontSize: 24, color: "#8A8D96" }}>Shown: ISO control pattern. The start sequence varies by model. Control colours are a teaching aid.</div>
      </div>
    </AbsoluteFill>
  );
};

// exterior shots (dust layer), as in v1
const EXTERIOR: Array<[number, number]> = [
  [0, 3.1], [22.4, 28.1], [56.5, 59.0], [60.05, 60.75], [61.6, 62.4], [83.3, 85.85], [86.6, 87.7], [88.6, 90.8],
];

export const JcbDocV4: React.FC = () => {
  usePoppins();
  const frame = useCurrentFrame();
  const { width: size } = useVideoConfig();
  const t = frame / FPS;
  const fi = Math.min(frame, LAST_SHOT);
  const an = anchors[fi] ?? {};
  const ext = EXTERIOR.some(([a, b]) => t >= a && t < b) ? 1 : 0;
  const covered = t >= DISC0 + 0.31;
  const pad = String(fi).padStart(5, "0");
  const wmO = interpolate(t, [3.0, 3.4], [0, 1], clamp) * interpolate(t, [DISC0, DISC0 + 0.3], [1, 0], clamp);
  const endStart = Math.round(END0 * FPS);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {covered ? null : (
        <>
          <Img src={staticFile(`jcb4/frames/f_${pad}.jpg`)} style={{ width: size, height: size, filter: "contrast(1.06) saturate(1.05) brightness(1.02)" }} />
          <Img src={staticFile(`jcb4/frames/f_${pad}.jpg`)} style={{ position: "absolute", width: size, height: size, filter: "blur(18px) brightness(1.4) contrast(2.2) saturate(1.3)", mixBlendMode: "screen", opacity: 0.1 }} />
          <Dust t={t} size={size} show={ext * 0.8} />
          <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 46%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.4) 100%)" }} />
        </>
      )}
      {LABELS.map((l, i) => {
        if (t < l.t0 - 0.05 || t > l.t1 + 0.05) return null;
        const keys = Array.isArray(l.a) ? l.a : [l.a];
        const pts = keys.map((k) => an[k]).filter((p) => p && p[0] > -0.05 && p[0] < 1.05 && p[1] > -0.05 && p[1] < 1.05) as XY[];
        return <KLabel key={i} l={l} t={t} pts={pts} box={[0, 0, size, size]} />;
      })}
      <TapRing t={t} p={an["display"]} />
      {CHIPS.map((c, i) => <KChip key={i} c={c} t={t} />)}
      {CARDS.map((c, i) => <KCard key={i} c={c} t={t} />)}
      <HoldBar t={t} />
      <Slow t={t} />
      <Speed t={t} />
      <Hero t={t} />
      <Watermark size={size} o={wmO} />
      <AbsoluteFill style={{ background: "#000", opacity: interpolate(t, [0, 0.4], [1, 0], clamp) }} />
      <Disclaimer t={t} />
      {frame >= endStart ? <EndCardK start={endStart} clickAt={endStart + 50} /> : null}
      <AbsoluteFill style={{ background: "#000", opacity: interpolate(t, [END1 - 0.35, END1], [0, 1], clamp) }} />
    </AbsoluteFill>
  );
};
