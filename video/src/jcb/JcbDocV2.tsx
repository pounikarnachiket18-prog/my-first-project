/**
 * JUST KNOW IT — "How a JCB Excavator Works" (v2 documentary cut, 3:00.5, 1080x1080 @ 30 fps).
 *
 * Composites the Blender/Cycles v2 sequence (public/jcb2/frames: f_ = full frame, a_/b_ = split-screen
 * halves: control on the left, machine on the right) with the teaching layer:
 *   IDENTIFY  numbered callouts with leader lines that track the 3D controls (anchors exported from Blender)
 *   EXPLAIN   chapter tags + "how this control works" cards
 *   DEMONSTRATE / RESULT  input → result chips, split-screen headers, live operator-input HUD with
 *             hydraulic-flow indicators (driven by the same timeline the animation was integrated from)
 *   REMEMBER  takeaway cards, recap grid, safety disclaimer, end card
 * Grade: warm documentary look, vignette, soft halation. No animated grain (keeps the <30 MB encode clean).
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
import anchorsJson from "../../public/jcb2/anchors.json";
import timelineJson from "../../public/jcb2/timeline.json";
import { K, Run, Typed, HandCircle, FlyWord, Pop, Pixel, CountGrid, CardBg, Confetti, EndCardK, usePoppins } from "./KineticJcb";

const FPS = 30;
export const V2_FRAMES = 5415;
const YELLOW = "#F4C400";
const CHAR = "#17191C";
const STEEL = "#AEB7BD";
const RED = "#E5483B";
const GREEN = "#5BD17A";
type XY = [number, number];
type AnchorRec = { shot: number; name: string; split: boolean; a?: Record<string, XY>; b?: Record<string, XY> };
const anchors = anchorsJson as unknown as AnchorRec[];
const TL = timelineJson as unknown as { cols: string[]; rows: Array<Array<number | string>>; dump_release: number };
const COL = Object.fromEntries(TL.cols.map((c, i) => [c, i])) as Record<string, number>;
const tl = (f: number, c: string) => TL.rows[Math.max(0, Math.min(TL.rows.length - 1, f))][COL[c]] as number;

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

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const fade = (t: number, t0: number, t1: number, r = 0.22) =>
  Math.min(interpolate(t, [t0, t0 + r], [0, 1], clamp), interpolate(t, [t1 - r, t1], [1, 0], clamp));

// ------------------------------------------------------------------ timeline data
const CHAPTERS: Array<{ t0: number; n: string; title: string }> = [
  { t0: 9.0, n: "01", title: "SAFETY FIRST" },
  { t0: 24.0, n: "02", title: "THE CAB" },
  { t0: 49.5, n: "03", title: "THE DIGGING END" },
  { t0: 57.5, n: "04", title: "START-UP" },
  { t0: 70.0, n: "05", title: "SWING & ARM" },
  { t0: 101.0, n: "06", title: "TRAVEL" },
  { t0: 125.5, n: "07", title: "BOOM & BUCKET" },
  { t0: 153.5, n: "08", title: "TRAVEL SPEED" },
  { t0: 159.5, n: "09", title: "SHUTDOWN" },
];
const CHAPTER_END = 168.5;

// panel: which half of a split-screen the anchor lives in ("a" left / "b" right); n = numbered callout
export type Label = { t0: number; t1: number; a: string | string[]; title: string; sub?: string; side?: "l" | "r"; n?: number; panel?: "a" | "b" };
const LABELS: Label[] = [
  // walk-around + safety
  { t0: 17.4, t1: 20.3, a: "cab", title: "SWING ZONE", sub: "Nobody inside this circle", side: "r" },
  { t0: 21.0, t1: 23.8, a: "belt", title: "SEAT BELT", sub: "On, every time", side: "r" },
  // cab tour (numbered 1–8)
  { t0: 27.2, t1: 30.4, a: "lock", n: 1, title: "ISOLATION LEVER", sub: "Up = isolated · Down = live", side: "r" },
  { t0: 30.7, t1: 33.9, a: "ljoy", n: 2, title: "LEFT JOYSTICK", sub: "Swing + arm", side: "r" },
  { t0: 34.2, t1: 37.4, a: "travel", n: 3, title: "TRAVEL LEVERS", sub: "One per track", side: "r" },
  { t0: 37.7, t1: 40.4, a: "pedal", n: 4, title: "TRAVEL PEDALS", sub: "Same job, by foot", side: "r" },
  { t0: 40.7, t1: 43.4, a: ["footL", "footR"], n: 5, title: "FOOTRESTS", sub: "Keep feet off the pedals", side: "r" },
  { t0: 43.7, t1: 45.3, a: "throttle", n: 6, title: "THROTTLE DIAL", sub: "Engine speed", side: "l" },
  { t0: 45.2, t1: 46.4, a: "start", n: 7, title: "START / STOP", sub: "Push button", side: "l" },
  { t0: 46.7, t1: 49.4, a: "rjoy", n: 8, title: "RIGHT JOYSTICK", sub: "Boom + bucket", side: "l" },
  { t0: 50.3, t1: 52.4, a: "boom", title: "BOOM", sub: "Lifts and lowers", side: "r" },
  { t0: 52.3, t1: 54.3, a: "arm", title: "ARM", sub: "Reaches in and out", side: "r" },
  { t0: 54.2, t1: 57.3, a: "bucket", title: "BUCKET", sub: "Curls to dig · opens to dump", side: "r" },
  // start-up
  { t0: 57.7, t1: 59.2, a: "start", title: "PRESS ONCE", sub: "Display wakes", side: "l" },
  { t0: 59.4, t1: 60.9, a: "display", title: "PIN IF PROMPTED", side: "l" },
  { t0: 61.1, t1: 63.3, a: "start", title: "PRESS AGAIN", sub: "Engine starts", side: "l" },
  { t0: 65.9, t1: 69.9, a: "throttle", title: "TURN UP", sub: "More rpm = more oil flow", side: "l" },
  // operation
  { t0: 75.0, t1: 78.8, a: "lock", title: "LEVER DOWN", sub: "Controls live", side: "r" },
  { t0: 77.0, t1: 78.8, a: "display", title: "UNLOCKED", side: "l" },
  { t0: 97.0, t1: 100.8, a: "armcyl", title: "ARM CYLINDER", sub: "Oil pushes the piston", side: "r" },
  { t0: 117.3, t1: 120.9, a: "sprocket", title: "DRIVE SPROCKET", sub: "Here = behind you = normal", side: "r" },
  { t0: 117.3, t1: 120.9, a: "idler", title: "IDLER", side: "l" },
  { t0: 121.3, t1: 125.3, a: "pedal", title: "PEDALS = LEVERS", side: "r" },
  { t0: 154.0, t1: 155.2, a: "display", title: "TURTLE", sub: "Low travel speed", side: "l" },
  { t0: 155.4, t1: 159.3, a: "display", title: "RABBIT", sub: "High travel speed", side: "l" },
  { t0: 163.6, t1: 165.1, a: "throttle", title: "IDLE", side: "l" },
  { t0: 165.3, t1: 166.7, a: "lock", title: "LEVER UP", sub: "Controls isolated", side: "r" },
  { t0: 166.9, t1: 168.4, a: "start", title: "ENGINE OFF", side: "l" },
];

export type Chip = { t0: number; t1: number; input?: string; result: string; warn?: boolean };
const CHIPS: Chip[] = [
  { t0: 63.6, t1: 65.5, result: "ENGINE RUNNING" },
  { t0: 71.1, t1: 74.3, input: "LEFT JOYSTICK ◀", result: "NO MOVEMENT", warn: true },
  { t0: 80.0, t1: 82.2, input: "LEFT JOYSTICK ◀", result: "SWINGS LEFT" },
  { t0: 82.5, t1: 85.3, input: "LEFT JOYSTICK ▶", result: "SWINGS RIGHT" },
  { t0: 91.3, t1: 93.4, input: "PULL BACK", result: "ARM IN" },
  { t0: 93.7, t1: 96.3, input: "PUSH FORWARD", result: "ARM OUT" },
  { t0: 104.7, t1: 107.4, input: "BOTH FORWARD", result: "STRAIGHT AHEAD" },
  { t0: 107.7, t1: 110.4, input: "BOTH BACK", result: "REVERSE" },
  { t0: 111.1, t1: 113.7, input: "LEFT FORWARD", result: "TURNS RIGHT" },
  { t0: 114.1, t1: 116.8, input: "RIGHT FORWARD", result: "TURNS LEFT" },
  { t0: 126.3, t1: 128.8, input: "RIGHT JOYSTICK · BACK", result: "BOOM UP" },
  { t0: 129.3, t1: 131.8, input: "RIGHT JOYSTICK · FORWARD", result: "BOOM DOWN" },
  { t0: 132.4, t1: 134.0, input: "RIGHT", result: "BUCKET OPEN" },
  { t0: 134.0, t1: 136.8, input: "PUSH FORWARD", result: "BOOM DOWN" },
  { t0: 137.7, t1: 139.0, input: "◀ + PULL BACK", result: "CURL + DIG" },
  { t0: 139.1, t1: 141.9, input: "PULL BACK", result: "LIFT THE LOAD" },
  { t0: 142.4, t1: 145.3, input: "LEFT JOYSTICK ◀", result: "SWING TO DUMP" },
  { t0: 145.8, t1: 149.8, input: "RIGHT JOYSTICK ▶", result: "BUCKET DUMPS" },
  { t0: 150.3, t1: 153.4, input: "SWING BACK", result: "CURL IN" },
  { t0: 159.9, t1: 163.3, input: "BUCKET", result: "ON THE GROUND" },
];

type CardKind = "LOOK CLOSER" | "HOW THIS CONTROL WORKS" | "WHAT HAPPENS NEXT?" | "REMEMBER THIS" | "COMMON BEGINNER MISTAKE" | "SAFETY FIRST";
type Card = { t0: number; t1: number; kind: CardKind; text: string; pos?: "top" | "bottom" };
const CARDS: Card[] = [
  { t0: 9.4, t1: 12.8, kind: "SAFETY FIRST", text: "Walk around the machine before every shift" },
  { t0: 13.3, t1: 16.3, kind: "LOOK CLOSER", text: "Leaks · damaged hoses · loose parts · debris in the tracks" },
  { t0: 24.3, t1: 26.8, kind: "LOOK CLOSER", text: "Eight controls run the whole machine" },
  { t0: 66.4, t1: 69.8, kind: "HOW THIS CONTROL WORKS", text: "The engine drives the hydraulic pump. More rpm = more oil = faster movement" },
  { t0: 70.2, t1: 71.4, kind: "WHAT HAPPENS NEXT?", text: "Engine running. Push the left joystick…", pos: "top" },
  { t0: 71.5, t1: 74.4, kind: "COMMON BEGINNER MISTAKE", text: "Nothing moves: the isolation lever is still UP", pos: "top" },
  { t0: 77.2, t1: 78.9, kind: "REMEMBER THIS", text: "Lever down before you operate. Lever up before you leave the seat" },
  { t0: 86.0, t1: 90.3, kind: "REMEMBER THIS", text: "Swing turns the upper body. The tracks stay still" },
  { t0: 96.8, t1: 100.8, kind: "HOW THIS CONTROL WORKS", text: "Pressurised oil drives the piston inside the cylinder", pos: "top" },
  { t0: 117.3, t1: 120.9, kind: "SAFETY FIRST", text: "Sprocket in front of you? The travel controls work in reverse" },
  { t0: 132.2, t1: 136.8, kind: "WHAT HAPPENS NEXT?", text: "Arm out · bucket open · boom down: ready to dig", pos: "top" },
  { t0: 156.0, t1: 159.3, kind: "SAFETY FIRST", text: "Low speed on slopes and in tight spaces" },
  { t0: 159.8, t1: 168.3, kind: "SAFETY FIRST", text: "Bucket down · throttle idle · lever up · engine off", pos: "top" },
];

const NOTES: Array<{ t0: number; t1: number; text: string }> = [
  { t0: 27.2, t1: 49.4, text: "ISO control pattern shown — check which pattern your machine uses" },
  { t0: 57.6, t1: 63.3, text: "Start sequence varies by model — follow your operator's manual" },
  { t0: 79.0, t1: 96.4, text: "ISO control pattern — check your machine" },
  { t0: 125.6, t1: 141.9, text: "ISO control pattern — check your machine" },
];

const SPLIT_HEAD: Array<{ t0: number; t1: number; l: string; r: string }> = [
  { t0: 70.0, t1: 74.5, l: "THE CONTROL", r: "THE RESULT" },
  { t0: 79.0, t1: 85.5, l: "THE CONTROL", r: "THE RESULT" },
  { t0: 90.5, t1: 96.5, l: "THE CONTROL", r: "THE RESULT" },
  { t0: 125.5, t1: 132.0, l: "THE CONTROL", r: "THE RESULT" },
  { t0: 137.0, t1: 142.0, l: "THE CONTROL", r: "THE RESULT" },
];
const SLOWMO: Array<[number, number]> = [[96.5, 101.0], [145.5, 150.0]];
const HUD_ON: Array<[number, number]> = [[70.0, 101.0], [101.0, 125.5], [125.5, 153.5], [159.5, 168.4]];

// exterior shots (dust layer)
const EXTERIOR: Array<[number, number]> = [
  [0, 20.5], [49.5, 57.5], [63.4, 65.6], [85.5, 90.5], [104, 121], [132, 137], [142, 153.5], [159.5, 163.5], [168.5, 180.5],
];

// ------------------------------------------------------------------ components
export const Dust: React.FC<{ t: number; size: number; show: number }> = ({ t, size, show }) => {
  if (show <= 0) return null;
  const motes = Array.from({ length: 22 }, (_, i) => {
    const sx = (Math.sin(i * 91.7) * 0.5 + 0.5) * size;
    const sy = (Math.sin(i * 47.3 + 1) * 0.5 + 0.5) * size;
    const x = (sx + t * (6 + (i % 5) * 3)) % size;
    const y = (sy + Math.sin(t * 0.4 + i) * 18 - t * (1 + (i % 3))) % size;
    const r = 1 + (i % 4) * 0.9;
    return <circle key={i} cx={x} cy={(y + size) % size} r={r} fill="#f1e6d2" opacity={0.1 + (i % 3) * 0.05} />;
  });
  return (
    <AbsoluteFill style={{ opacity: show, filter: "blur(1.2px)" }}>
      <svg width={size} height={size}>{motes}</svg>
    </AbsoluteFill>
  );
};

const Badge: React.FC<{ n: number; s?: number }> = ({ n, s = 40 }) => (
  <div
    style={{
      width: s, height: s, borderRadius: s / 2, background: YELLOW, color: CHAR, display: "inline-flex",
      alignItems: "center", justifyContent: "center", fontFamily: "JKI Display", fontWeight: 900, fontSize: s * 0.58,
      marginRight: 12, flexShrink: 0,
    }}
  >
    {n}
  </div>
);

// box = panel rectangle in px: [x0, y0, w, h] — labels are placed inside it (full frame or one split half)
const LabelView: React.FC<{ l: Label; t: number; pts: XY[]; box: [number, number, number, number] }> = ({ l, t, pts, box }) => {
  const o = fade(t, l.t0, l.t1);
  if (o <= 0 || pts.length === 0) return null;
  const [bx, by, bw, bh] = box;
  const P = pts.map((p) => [bx + p[0] * bw, by + p[1] * bh] as XY);
  const cx = P.reduce((s, p) => s + p[0], 0) / P.length;
  const cy = P.reduce((s, p) => s + p[1], 0) / P.length;
  const wantRight = (l.side ?? "r") === "r";
  const roomR = bx + bw - cx, roomL = cx - bx;
  const boxW = Math.max(l.title.length * 20.5 + (l.n ? 52 : 0), (l.sub ?? "").length * 11.6) + 40;
  const right = wantRight ? roomR > boxW + 80 || roomR > roomL : !(roomL > boxW + 80 || roomL > roomR);
  const dx = right ? 1 : -1;
  const margin = 30;
  const exRaw = cx + dx * Math.min(bw * 0.12, 120);
  const ex = right
    ? Math.max(bx + 40, Math.min(bx + bw - margin - 30 - boxW, exRaw))
    : Math.min(bx + bw - 40, Math.max(bx + margin + 30 + boxW, exRaw));
  const ey = Math.max(by + 170, Math.min(by + bh - 190, cy - bh * 0.1));
  const grow = interpolate(t, [l.t0, l.t0 + 0.35], [0, 1], clamp);
  const lx = cx + (ex - cx) * grow;
  const ly = cy + (ey - cy) * grow;
  const pulseR = 13 + 4 * Math.sin(t * 6);
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <svg width="100%" height="100%" style={{ position: "absolute" }}>
        {P.map((p, i) => (
          <g key={i}>
            <circle cx={p[0]} cy={p[1]} r={pulseR} fill="none" stroke={YELLOW} strokeWidth={2.5} opacity={0.6} />
            <circle cx={p[0]} cy={p[1]} r={5.5} fill={YELLOW} />
            <line x1={p[0]} y1={p[1]} x2={lx} y2={ly} stroke={YELLOW} strokeWidth={2.5} opacity={0.95} />
          </g>
        ))}
        <line x1={lx} y1={ly} x2={lx + dx * 24 * grow} y2={ly} stroke={YELLOW} strokeWidth={2.5} />
      </svg>
      <div
        style={{
          position: "absolute",
          top: ly - 31,
          left: right ? lx + 30 : undefined,
          right: right ? undefined : 1080 - lx + 30,
          opacity: grow,
          transform: `translateX(${(1 - grow) * dx * -14}px)`,
        }}
      >
        <div
          style={{
            display: "flex", alignItems: "center", flexDirection: right ? "row" : "row-reverse",
            background: "rgba(23,25,28,0.84)", padding: "10px 16px 11px",
            borderLeft: right ? `5px solid ${YELLOW}` : undefined, borderRight: right ? undefined : `5px solid ${YELLOW}`,
          }}
        >
          {l.n ? <div style={{ marginLeft: right ? 0 : 12 }}><Badge n={l.n} /></div> : null}
          <div style={{ textAlign: right ? "left" : "right" }}>
            <div style={{ fontFamily: "JKI", fontWeight: 700, fontSize: 28, letterSpacing: 2, color: "#fff", whiteSpace: "nowrap" }}>{l.title}</div>
            {l.sub ? <div style={{ fontFamily: "JKI", fontWeight: 600, fontSize: 21, color: STEEL, marginTop: 2, whiteSpace: "nowrap" }}>{l.sub}</div> : null}
          </div>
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
    <div style={{ position: "absolute", bottom: size * 0.075, width: "100%", display: "flex", justifyContent: "center", opacity: o, transform: `translateY(${y}px)` }}>
      <div style={{ display: "flex", alignItems: "stretch", fontFamily: "JKI", fontWeight: 700, fontSize: 28, letterSpacing: 2 }}>
        {c.input ? <div style={{ background: "rgba(23,25,28,0.88)", color: "#fff", padding: "12px 20px" }}>{c.input}</div> : null}
        <div style={{ background: c.warn ? RED : YELLOW, color: c.warn ? "#fff" : CHAR, padding: "12px 22px" }}>{c.input ? "→ " : ""}{c.result}</div>
      </div>
    </div>
  );
};

const CARD_COL: Record<CardKind, string> = {
  "LOOK CLOSER": YELLOW,
  "HOW THIS CONTROL WORKS": "#7FC8F8",
  "WHAT HAPPENS NEXT?": "#FFFFFF",
  "REMEMBER THIS": YELLOW,
  "COMMON BEGINNER MISTAKE": RED,
  "SAFETY FIRST": "#FF9F1C",
};
const CARD_ICON: Record<CardKind, string> = {
  "LOOK CLOSER": "◎", "HOW THIS CONTROL WORKS": "⚙", "WHAT HAPPENS NEXT?": "?", "REMEMBER THIS": "★",
  "COMMON BEGINNER MISTAKE": "✕", "SAFETY FIRST": "⚠",
};
const CardView: React.FC<{ c: Card; t: number; size: number }> = ({ c, t, size }) => {
  const o = fade(t, c.t0, c.t1, 0.3);
  if (o <= 0) return null;
  const col = CARD_COL[c.kind];
  const wipe = interpolate(t, [c.t0, c.t0 + 0.45], [0, 1], clamp);
  const top = (c.pos ?? "bottom") === "top";
  return (
    <div style={{ position: "absolute", left: size * 0.055, right: size * 0.055, ...(top ? { top: size * 0.235 } : { bottom: size * 0.07 }), opacity: o, display: "flex", justifyContent: top ? "flex-start" : "center" }}>
      <div style={{ background: "rgba(16,17,19,0.86)", borderTop: `4px solid ${col}`, padding: "14px 26px 18px", maxWidth: top ? size * 0.62 : size * 0.86, clipPath: `inset(0 ${(1 - wipe) * 100}% 0 0)` }}>
        <div style={{ fontFamily: "JKI", fontWeight: 700, fontSize: 21, letterSpacing: 4, color: col, display: "flex", alignItems: "center", gap: 10 }}>
          <span style={{ fontSize: 24 }}>{CARD_ICON[c.kind]}</span>
          {c.kind}
        </div>
        <div style={{ fontFamily: "JKI", fontWeight: 700, fontSize: 32, color: "#fff", marginTop: 6, lineHeight: 1.2 }}>{c.text}</div>
      </div>
    </div>
  );
};

const NoteView: React.FC<{ t: number; size: number }> = ({ t, size }) => {
  const n = NOTES.find((x) => t >= x.t0 && t < x.t1);
  if (!n) return null;
  const o = fade(t, n.t0, n.t1, 0.4) * 0.92;
  return (
    <div style={{ position: "absolute", bottom: size * 0.018, width: "100%", textAlign: "center", opacity: o, fontFamily: "JKI", fontWeight: 600, fontSize: 19, color: "rgba(255,255,255,0.86)", textShadow: "0 1px 4px rgba(0,0,0,0.9)", letterSpacing: 0.5 }}>
      ⓘ {n.text}
    </div>
  );
};

const ChapterTag: React.FC<{ t: number; size: number }> = ({ t, size }) => {
  let ch: (typeof CHAPTERS)[number] | undefined;
  for (const c of CHAPTERS) if (t >= c.t0) ch = c;
  if (!ch || t >= CHAPTER_END) return null;
  const big = fade(t, ch.t0 + 0.15, ch.t0 + 2.2, 0.3);
  const small = interpolate(t, [ch.t0 + 2.0, ch.t0 + 2.4], [0, 1], clamp) * fade(t, ch.t0, CHAPTER_END, 0.3);
  const bar = interpolate(t, [ch.t0 + 0.15, ch.t0 + 0.8], [0, 1], clamp);
  return (
    <>
      {big > 0 ? (
        <div style={{ position: "absolute", left: size * 0.04, top: size * 0.11, opacity: big, background: "rgba(14,15,17,0.72)", padding: "12px 22px 14px" }}>
          <div style={{ display: "flex", alignItems: "baseline", gap: 14 }}>
            <div style={{ fontFamily: "JKI Display", fontWeight: 900, fontSize: 50, color: YELLOW }}>{ch.n}</div>
            <div style={{ fontFamily: "JKI Display", fontWeight: 900, fontSize: 50, color: "#fff", textShadow: "0 3px 16px rgba(0,0,0,0.6)" }}>{ch.title}</div>
          </div>
          <div style={{ width: 300 * bar, height: 4, background: YELLOW, marginTop: 8 }} />
        </div>
      ) : null}
      {small > 0 ? (
        <div style={{ position: "absolute", right: size * 0.035, top: size * 0.04, opacity: small * 0.9, fontFamily: "JKI", fontWeight: 700, fontSize: 18, letterSpacing: 3, color: "#fff", background: "rgba(16,17,19,0.6)", padding: "6px 12px", borderRight: `3px solid ${YELLOW}` }}>
          <span style={{ color: YELLOW }}>{ch.n}</span> · {ch.title}
        </div>
      ) : null}
    </>
  );
};

// operator-input HUD: joystick positions, travel levers, isolation state, hydraulic flow per function
const Stick: React.FC<{ x: number; y: number; label: string }> = ({ x, y, label }) => {
  const R = 34;
  const active = Math.hypot(x, y) > 0.05;
  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center" }}>
      <svg width={R * 2 + 8} height={R * 2 + 8}>
        <circle cx={R + 4} cy={R + 4} r={R} fill="rgba(255,255,255,0.06)" stroke="rgba(255,255,255,0.35)" strokeWidth={1.5} />
        <line x1={R + 4 - R} y1={R + 4} x2={R + 4 + R} y2={R + 4} stroke="rgba(255,255,255,0.18)" />
        <line x1={R + 4} y1={4} x2={R + 4} y2={R * 2 + 4} stroke="rgba(255,255,255,0.18)" />
        <line x1={R + 4} y1={R + 4} x2={R + 4 + x * (R - 9)} y2={R + 4 - y * (R - 9)} stroke={YELLOW} strokeWidth={3} opacity={active ? 1 : 0} />
        <circle cx={R + 4 + x * (R - 9)} cy={R + 4 - y * (R - 9)} r={9} fill={active ? YELLOW : "#80868b"} />
      </svg>
      <div style={{ fontFamily: "JKI", fontWeight: 700, fontSize: 15, letterSpacing: 2, color: STEEL, marginTop: 3 }}>{label}</div>
    </div>
  );
};
const Lever: React.FC<{ v: number; label: string }> = ({ v, label }) => {
  const H = 68;
  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", marginTop: 4 }}>
      <svg width={18} height={H + 8}>
        <rect x={6} y={4} width={6} height={H} rx={3} fill="rgba(255,255,255,0.14)" />
        <rect x={6} y={v >= 0 ? 4 + H / 2 - (v * H) / 2 : 4 + H / 2} width={6} height={(Math.abs(v) * H) / 2} fill={YELLOW} />
        <rect x={1} y={4 + H / 2 - 1.5 - (v * (H - 10)) / 2} width={16} height={7} rx={2} fill={Math.abs(v) > 0.05 ? YELLOW : "#80868b"} />
      </svg>
      <div style={{ fontFamily: "JKI", fontWeight: 700, fontSize: 15, letterSpacing: 1, color: STEEL, marginTop: 3 }}>{label}</div>
    </div>
  );
};
const Flow: React.FC<{ v: number; label: string }> = ({ v, label }) => {
  const a = Math.min(1, Math.abs(v));
  const segs = 8;
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 8, height: 18 }}>
      <div style={{ width: 70, fontFamily: "JKI", fontWeight: 700, fontSize: 14, letterSpacing: 1.5, color: a > 0.05 ? "#fff" : STEEL }}>{label}</div>
      <div style={{ display: "flex", gap: 2 }}>
        {Array.from({ length: segs }, (_, i) => (
          <div key={i} style={{ width: 9, height: 10, background: (i + 0.5) / segs < a ? YELLOW : "rgba(255,255,255,0.13)" }} />
        ))}
      </div>
    </div>
  );
};
const HUD: React.FC<{ f: number; t: number; size: number; split: boolean }> = ({ f, t, size, split }) => {
  const win = HUD_ON.find(([a, b]) => t >= a && t < b);
  if (!win) return null;
  const o = fade(t, win[0], win[1], 0.4);
  const live = tl(f, "live") > 0.5;
  return (
    <div style={{ position: "absolute", right: size * 0.03, top: size * 0.095, opacity: o * 0.97, transform: `scale(${split ? 0.8 : 1})`, transformOrigin: "top right", background: "rgba(14,15,17,0.78)", borderTop: `3px solid ${YELLOW}`, padding: "10px 12px 10px", width: 262 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 6 }}>
        <div style={{ fontFamily: "JKI", fontWeight: 700, fontSize: 14, letterSpacing: 2.5, color: STEEL }}>OPERATOR INPUT</div>
        <div style={{ fontFamily: "JKI", fontWeight: 700, fontSize: 13, letterSpacing: 1.5, color: CHAR, background: live ? GREEN : RED, padding: "2px 7px" }}>
          {live ? "LIVE" : "ISOLATED"}
        </div>
      </div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
        <Stick x={tl(f, "lx")} y={tl(f, "ly")} label="LEFT" />
        <div style={{ display: "flex", gap: 6 }}>
          <Lever v={tl(f, "tl")} label="L" />
          <Lever v={tl(f, "tr")} label="R" />
        </div>
        <Stick x={tl(f, "rx")} y={tl(f, "ry")} label="RIGHT" />
      </div>
      <div style={{ height: 1, background: "rgba(255,255,255,0.15)", margin: "8px 0 6px" }} />
      <div style={{ fontFamily: "JKI", fontWeight: 700, fontSize: 12, letterSpacing: 2.5, color: STEEL, marginBottom: 4 }}>HYDRAULIC FLOW</div>
      <Flow v={tl(f, "sw_v") / 0.42} label="SWING" />
      <Flow v={tl(f, "arm_v") / 0.42} label="ARM" />
      <Flow v={tl(f, "boom_v") / 0.16} label="BOOM" />
      <Flow v={tl(f, "bkt_v") / 0.95} label="BUCKET" />
      <Flow v={Math.max(Math.abs(tl(f, "vL")), Math.abs(tl(f, "vR"))) / 0.55} label="TRACKS" />
    </div>
  );
};

const SlowMoTag: React.FC<{ t: number; size: number }> = ({ t, size }) => {
  const w = SLOWMO.find(([a, b]) => t >= a && t < b);
  if (!w) return null;
  const o = fade(t, w[0], w[1], 0.3);
  return (
    <div style={{ position: "absolute", left: size * 0.055, top: size * 0.12, opacity: o, display: "flex", alignItems: "center", gap: 10, fontFamily: "JKI", fontWeight: 700, fontSize: 22, letterSpacing: 4, color: "#fff", textShadow: "0 2px 8px rgba(0,0,0,0.7)" }}>
      <div style={{ width: 12, height: 12, borderRadius: 6, background: RED, opacity: 0.5 + 0.5 * Math.sin(t * 5) }} />
      SLOW MOTION
    </div>
  );
};

const SplitHeads: React.FC<{ t: number; size: number }> = ({ t, size }) => {
  const s = SPLIT_HEAD.find((x) => t >= x.t0 && t < x.t1);
  if (!s) return null;
  const o = fade(t, s.t0, s.t1, 0.25) * interpolate(t, [s.t0 + 0.1, s.t0 + 0.5], [0, 1], clamp);
  const st: React.CSSProperties = { position: "absolute", top: size * 0.045, fontFamily: "JKI", fontWeight: 700, fontSize: 18, letterSpacing: 4, color: "#fff", background: "rgba(16,17,19,0.7)", padding: "6px 12px" };
  return (
    <div style={{ opacity: o }}>
      <div style={{ ...st, left: size * 0.5 - 20, transform: "translateX(-100%)", borderRight: `3px solid ${YELLOW}` }}>{s.l}</div>
      <div style={{ ...st, left: size * 0.5 + 20, borderLeft: `3px solid ${YELLOW}` }}>{s.r}</div>
    </div>
  );
};

export const Watermark: React.FC<{ size: number; o: number }> = ({ size, o }) => (
  <Img src={staticFile("jcb/logo_white.png")} style={{ position: "absolute", bottom: size * 0.035, right: size * 0.035, width: size * 0.105, opacity: 0.5 * o, filter: "drop-shadow(0 2px 6px rgba(0,0,0,0.6))" }} />
);

const Title: React.FC<{ t: number; size: number }> = ({ t, size }) => {
  const o = fade(t, 4.9, 8.8, 0.45);
  if (o <= 0) return null;
  const w = interpolate(t, [4.9, 5.7], [0, 1], clamp);
  const rise = interpolate(t, [4.9, 5.8], [18, 0], clamp);
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(10,11,13,0.72) 0%, rgba(10,11,13,0) 52%)" }} />
      <div style={{ position: "absolute", left: size * 0.06, bottom: size * 0.09, transform: `translateY(${rise}px)` }}>
        <Img src={staticFile("jcb/logo_white.png")} style={{ width: size * 0.2, marginBottom: 22 }} />
        <div style={{ width: 110 * w, height: 5, background: YELLOW, marginBottom: 16 }} />
        <div style={{ fontFamily: "JKI", fontWeight: 600, fontSize: 24, letterSpacing: 6, color: STEEL }}>JUST KNOW IT · ENGINEERING</div>
        <div style={{ fontFamily: "JKI Display", fontWeight: 900, fontSize: 74, color: "#fff", lineHeight: 1.0, marginTop: 10, textShadow: "0 3px 18px rgba(0,0,0,0.55)" }}>
          HOW A JCB
          <br />
          EXCAVATOR WORKS
        </div>
        <div style={{ fontFamily: "JKI", fontWeight: 600, fontSize: 27, color: "#e8e8e8", marginTop: 14 }}>Every control, explained.</div>
      </div>
    </AbsoluteFill>
  );
};

const RECAP = [
  ["ISOLATION LEVER", "Up = isolated · Down = live"],
  ["LEFT JOYSTICK", "◀ ▶ swing · ▲ ▼ arm"],
  ["RIGHT JOYSTICK", "▲ ▼ boom · ◀ ▶ bucket"],
  ["TRAVEL LEVERS / PEDALS", "One per track"],
  ["THROTTLE DIAL", "Engine speed = oil flow"],
  ["START / STOP", "Press to wake · press to start"],
  ["TURTLE / RABBIT", "Low / high travel speed"],
  ["SHUTDOWN", "Bucket down · idle · lever up · off"],
];
const Recap: React.FC<{ t: number; size: number }> = ({ t, size }) => {
  const t0 = 168.7, t1 = 174.5;
  const o = fade(t, t0, t1, 0.4);
  if (o <= 0) return null;
  return (
    <AbsoluteFill style={{ background: `rgba(10,11,13,${0.72 * o})`, alignItems: "center", justifyContent: "center" }}>
      <div style={{ opacity: o, width: size * 0.88 }}>
        <div style={{ fontFamily: "JKI", fontWeight: 700, fontSize: 22, letterSpacing: 5, color: YELLOW, display: "flex", gap: 10, alignItems: "center" }}>★ REMEMBER THIS</div>
        <div style={{ fontFamily: "JKI Display", fontWeight: 900, fontSize: 54, color: "#fff", margin: "4px 0 22px" }}>THE WHOLE MACHINE</div>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 14 }}>
          {RECAP.map(([h, s], i) => {
            const k = interpolate(t, [t0 + 0.25 + i * 0.22, t0 + 0.6 + i * 0.22], [0, 1], clamp);
            return (
              <div key={i} style={{ opacity: k, transform: `translateY(${(1 - k) * 14}px)`, background: "rgba(255,255,255,0.07)", borderLeft: `4px solid ${YELLOW}`, padding: "13px 16px", display: "flex", alignItems: "center" }}>
                <Badge n={i + 1} s={36} />
                <div>
                  <div style={{ fontFamily: "JKI", fontWeight: 700, fontSize: 23, letterSpacing: 1.5, color: "#fff" }}>{h}</div>
                  <div style={{ fontFamily: "JKI", fontWeight: 600, fontSize: 19, color: STEEL, marginTop: 2 }}>{s}</div>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

const Disclaimer: React.FC<{ t: number; size: number }> = ({ t, size }) => {
  const o = fade(t, 174.5, 178.1, 0.4);
  if (o <= 0) return null;
  return (
    <AbsoluteFill style={{ background: `rgba(10,11,13,${0.86 * o})`, alignItems: "center", justifyContent: "center" }}>
      <div style={{ opacity: o, width: size * 0.78, textAlign: "center" }}>
        <div style={{ fontFamily: "JKI", fontWeight: 700, fontSize: 24, letterSpacing: 5, color: "#FF9F1C" }}>⚠ SAFETY FIRST</div>
        <div style={{ fontFamily: "JKI", fontWeight: 700, fontSize: 38, color: "#fff", lineHeight: 1.3, marginTop: 18 }}>
          This film is an introduction — not training or certification.
        </div>
        <div style={{ fontFamily: "JKI", fontWeight: 600, fontSize: 27, color: "#d6d9dc", lineHeight: 1.45, marginTop: 20 }}>
          Operate an excavator only after supervised training with a qualified instructor, and always follow your machine's official JCB operator's manual.
        </div>
      </div>
    </AbsoluteFill>
  );
};

const EndCard: React.FC<{ t: number; size: number }> = ({ t, size }) => {
  const o = interpolate(t, [177.9, 178.5], [0, 1], clamp);
  if (o <= 0) return null;
  const s = interpolate(t, [177.9, 180.5], [0.95, 1.0], clamp);
  const out = interpolate(t, [180.0, 180.5], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ background: `rgba(10,11,13,${o})`, justifyContent: "center", alignItems: "center" }}>
      <div style={{ opacity: o * out, transform: `scale(${s})`, display: "flex", flexDirection: "column", alignItems: "center" }}>
        <Img src={staticFile("jcb/logo_white.png")} style={{ width: size * 0.42 }} />
        <div style={{ width: 120, height: 4, background: YELLOW, margin: "26px 0 18px" }} />
        <div style={{ fontFamily: "JKI", fontWeight: 600, fontSize: 30, letterSpacing: 4, color: STEEL }}>CURIOSITY STARTS HERE.</div>
      </div>
    </AbsoluteFill>
  );
};

// dip through black around chapter changes (purposeful transitions; the 3D cut itself is hard)
const DIPS = [24.0, 57.5, 70.0, 101.0, 125.5, 153.5, 159.5, 168.5];
const dipAt = (t: number) => Math.max(0, ...DIPS.map((d) => 1 - Math.abs(t - d) / 0.17));

const Frame: React.FC<{ fi: number; size: number; dir?: string }> = ({ fi, size, dir = "jcb2/frames" }) => {
  const rec = anchors[fi];
  const pad = String(fi).padStart(5, "0");
  const grade = "contrast(1.06) saturate(1.05) brightness(1.02)";
  if (rec?.split) {
    return (
      <>
        <Img src={staticFile(`${dir}/a_${pad}.jpg`)} style={{ position: "absolute", left: 0, top: 0, width: size / 2, height: size, filter: grade }} />
        <Img src={staticFile(`${dir}/b_${pad}.jpg`)} style={{ position: "absolute", left: size / 2, top: 0, width: size / 2, height: size, filter: grade }} />
        <div style={{ position: "absolute", left: size / 2 - 3, top: 0, width: 6, height: size, background: YELLOW, boxShadow: "0 0 12px rgba(0,0,0,0.6)" }} />
      </>
    );
  }
  return (
    <>
      <Img src={staticFile(`${dir}/f_${pad}.jpg`)} style={{ width: size, height: size, filter: grade }} />
      <Img src={staticFile(`${dir}/f_${pad}.jpg`)} style={{ position: "absolute", width: size, height: size, filter: "blur(18px) brightness(1.4) contrast(2.2) saturate(1.3)", mixBlendMode: "screen", opacity: 0.1 }} />
    </>
  );
};

export const JcbDocV2: React.FC = () => {
  useFonts();
  const frame = useCurrentFrame();
  const { width: size } = useVideoConfig();
  const t = frame / FPS;
  const fi = Math.min(frame, V2_FRAMES - 1);
  const rec = anchors[fi];
  const ext = EXTERIOR.some(([a, b]) => t >= a && t < b) ? 1 : 0;
  const wmO = interpolate(t, [9.0, 9.6], [0, 1], clamp) * interpolate(t, [168.5, 169.0], [1, 0], clamp);
  const half = size / 2;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Frame fi={fi} size={size} />
      <Dust t={t} size={size} show={ext * 0.8} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 46%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.4) 100%)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(60,40,15,0.06), rgba(23,25,28,0.08))", mixBlendMode: "multiply" }} />
      {LABELS.map((l, i) => {
        if (!rec || t < l.t0 - 0.05 || t > l.t1 + 0.05) return null;
        const keys = Array.isArray(l.a) ? l.a : [l.a];
        const panel = l.panel ?? "a";
        const src = rec.split ? rec[panel] : rec.a;
        const pts = keys.map((k) => src?.[k]).filter(Boolean) as XY[];
        const box: [number, number, number, number] = rec.split ? (panel === "a" ? [0, 0, half, size] : [half, 0, half, size]) : [0, 0, size, size];
        return <LabelView key={i} l={l} t={t} pts={pts} box={box} />;
      })}
      <SplitHeads t={t} size={size} />
      <HUD f={fi} t={t} size={size} split={!!rec?.split} />
      <SlowMoTag t={t} size={size} />
      <ChapterTag t={t} size={size} />
      {CHIPS.map((c, i) => <ChipView key={i} c={c} t={t} size={size} />)}
      {CARDS.map((c, i) => <CardView key={i} c={c} t={t} size={size} />)}
      <NoteView t={t} size={size} />
      <Title t={t} size={size} />
      <Watermark size={size} o={wmO} />
      <Recap t={t} size={size} />
      <Disclaimer t={t} size={size} />
      <EndCard t={t} size={size} />
      <AbsoluteFill style={{ background: "#000", opacity: Math.max(dipAt(t), interpolate(t, [0, 0.5], [1, 0], clamp)) }} />
    </AbsoluteFill>
  );
};

// ================================================================== v3: simple cut (follows the reference)
// Re-edit of the same v2 renders, in the reference's order: one control at a time, label + input → result.
// Removed for clarity: walk-around chapter, HUD, chapter tags, most cards, footnotes, cylinder slow-mo,
// sprocket aside, dig set-up, shutdown, recap grid. Kept: short safety/accuracy disclaimer + end card.
// EDL: [sourceStart, sourceEnd] in v2 seconds, played back to back.
export const V3_EDL: Array<[number, number]> = [
  [0.4, 3.0],     // hero
  [4.5, 8.9],     // crane + title
  [24.2, 26.4],   // the cab (colour-coded controls)
  [20.6, 23.6],   // dashboard: Ganpati Bappa + radio
  [27.0, 49.5],   // cab: 8 controls, one at a time
  [49.8, 57.4],   // boom / arm / bucket
  [57.5, 68.8],   // start-up + throttle
  [70.0, 79.0],   // not yet: isolation lever → controls live
  [79.0, 85.5],   // swing
  [85.5, 89.6],   // only the top turns
  [90.5, 96.5],   // arm in / out
  [101.0, 117.0], // travel: forward, reverse, turns
  [121.0, 124.0], // pedals = levers
  [125.5, 132.0], // boom up / down
  [137.0, 142.0], // curl + lift
  [145.5, 150.0], // dump (slow motion)
  [153.5, 159.5], // turtle / rabbit
  [168.5, 176.5], // outro: disclaimer + end card
];
const V3_STARTS = V3_EDL.reduce<number[]>((acc, [a, b], i) => [...acc, (acc[i] ?? 0) + (b - a)], [0]);
export const V3_FRAMES = Math.round(V3_STARTS[V3_STARTS.length - 1] * FPS);
const V3_DROP_LABELS = new Set(["SWING ZONE", "SEAT BELT", "ARM CYLINDER", "DRIVE SPROCKET", "IDLER", "IDLE", "LEVER UP", "ENGINE OFF"]);
const V3_LABELS = LABELS.filter((l) => !V3_DROP_LABELS.has(l.title));
const V3_CARDS: Card[] = [
  { t0: 71.5, t1: 74.4, kind: "COMMON BEGINNER MISTAKE", text: "Nothing moves: the isolation lever is still UP", pos: "top" },
  { t0: 85.9, t1: 89.6, kind: "REMEMBER THIS", text: "Only the top turns. The tracks stay still" },
];
const v3Map = (tOut: number) => {
  let i = 0;
  while (i < V3_EDL.length - 1 && tOut >= V3_STARTS[i + 1]) i++;
  return { i, ts: V3_EDL[i][0] + (tOut - V3_STARTS[i]), local: tOut - V3_STARTS[i] };
};
const OUTRO = V3_STARTS[V3_EDL.length - 1];

const outF = (ts: number) => {
  for (let k = 0; k < V3_EDL.length; k++) {
    const [a, b] = V3_EDL[k];
    if (ts >= a - 1e-6 && ts <= b + 1e-6) return Math.round((V3_STARTS[k] + ts - a) * FPS);
  }
  return -99999;
};
const typeN = (t: number, t0: number, cps = 28) => Math.max(0, Math.floor((t - t0) * cps));

// ------------------------------------------------------------------ v3 kinetic layer (mindset-mode style)
export const KLabel: React.FC<{ l: Label; t: number; pts: XY[]; box: [number, number, number, number] }> = ({ l, t, pts, box }) => {
  const o = fade(t, l.t0, l.t1, 0.18);
  if (o <= 0 || pts.length === 0) return null;
  const [bx, by, bw, bh] = box;
  const P = pts.map((p) => [bx + p[0] * bw, by + p[1] * bh] as XY);
  const cx = P.reduce((s2, p) => s2 + p[0], 0) / P.length;
  const cy = P.reduce((s2, p) => s2 + p[1], 0) / P.length;
  const title = l.title.toLowerCase();
  const sub = (l.sub ?? "").toLowerCase();
  const boxW = Math.max(title.length * 20 + (l.n ? 62 : 0), sub.length * 12.5) + 44;
  const roomR = bx + bw - cx, roomL = cx - bx;
  const wantRight = (l.side ?? "r") === "r";
  const right = wantRight ? roomR > boxW + 80 || roomR > roomL : !(roomL > boxW + 80 || roomL > roomR);
  const dx = right ? 1 : -1;
  const exRaw = cx + dx * Math.min(bw * 0.12, 120);
  const ex = right ? Math.max(bx + 40, Math.min(bx + bw - 30 - boxW, exRaw)) : Math.min(bx + bw - 40, Math.max(bx + 30 + boxW, exRaw));
  const ey = Math.max(by + 170, Math.min(by + bh - 190, cy - bh * 0.1));
  const grow = interpolate(t, [l.t0, l.t0 + 0.3], [0, 1], clamp);
  const circ = interpolate(t, [l.t0, l.t0 + 0.45], [0, 1], clamp);
  const pop = interpolate(t, [l.t0 + 0.12, l.t0 + 0.32], [0.6, 1], { ...clamp, easing: (x) => 1 - Math.pow(1 - x, 3) * Math.cos(x * 4) });
  const nT = typeN(t, l.t0 + 0.2, 30);
  const nS = typeN(t, l.t0 + 0.25 + title.length / 30, 34);
  const blink = Math.floor(t * 3.75) % 2 === 0;
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <svg width="100%" height="100%" style={{ position: "absolute", overflow: "visible" }}>
        {P.map((p, k) => (
          <line key={k} x1={p[0]} y1={p[1]} x2={cx + (ex - cx) * grow} y2={cy + (ey - cy) * grow} stroke="#fff" strokeWidth={3} strokeLinecap="round" opacity={0.95} style={{ filter: "drop-shadow(0 1px 3px rgba(0,0,0,0.7))" }} />
        ))}
      </svg>
      {P.map((p, k) => (
        <div key={k} style={{ position: "absolute", left: p[0] - 46, top: p[1] - 30, width: 92, height: 60 }}>
          <HandCircle h={circ} style={{ left: 0, top: 0, width: "100%", height: "100%" }} width={4.5} />
        </div>
      ))}
      <div
        style={{
          position: "absolute",
          top: ey - 34,
          left: right ? ex + 6 : undefined,
          right: right ? undefined : 1080 - ex + 6,
          transform: `scale(${pop})`,
          transformOrigin: right ? "left center" : "right center",
          opacity: grow,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", flexDirection: right ? "row" : "row-reverse", gap: 14, background: "rgba(246,246,248,0.96)", borderRadius: 16, padding: "10px 20px 8px 12px", boxShadow: "0 10px 28px rgba(0,0,0,0.35)" }}>
          {l.n ? (
            <div style={{ background: K.red, color: "#fff", fontFamily: K.font, fontWeight: 800, fontSize: 34, width: 50, height: 50, borderRadius: 8, display: "flex", alignItems: "center", justifyContent: "center", paddingTop: 4, boxShadow: "0 4px 0 #8E0F04" }}>{l.n}</div>
          ) : null}
          <div style={{ textAlign: right ? "left" : "right", minWidth: title.length * 19 }}>
            <div style={{ fontFamily: K.font, fontWeight: 800, fontSize: 34, color: K.ink, whiteSpace: "nowrap", lineHeight: 1.15 }}>
              {title.slice(0, nT)}
              {nT < title.length || (!sub && blink) ? <span style={{ display: "inline-block", width: 3, height: 30, background: K.ink, marginLeft: 4, verticalAlign: "-4px" }} /> : null}
            </div>
            {sub ? (
              <div style={{ fontFamily: K.font, fontWeight: 600, fontSize: 22, color: "#5A5D66", whiteSpace: "nowrap", minHeight: 28 }}>{sub.slice(0, nS)}</div>
            ) : null}
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const KChip: React.FC<{ c: Chip; t: number }> = ({ c, t }) => {
  const o = fade(t, c.t0, c.t1, 0.2);
  if (o <= 0 || !c.result) return null;
  const inp = (c.input ?? "").toLowerCase();
  const res = c.result.toLowerCase();
  const nI = typeN(t, c.t0, 34);
  const rAt = c.t0 + (inp ? inp.length / 34 + 0.1 : 0);
  const rp = interpolate(t, [rAt, rAt + 0.22], [0, 1], { ...clamp, easing: (x) => 1 + 2.2 * Math.pow(x - 1, 3) + 1.2 * Math.pow(x - 1, 2) });
  return (
    <div style={{ position: "absolute", bottom: 70, width: "100%", display: "flex", justifyContent: "center", alignItems: "center", gap: 14, opacity: o }}>
      {inp ? (
        <div style={{ background: "rgba(20,20,24,0.9)", color: "#fff", fontFamily: K.font, fontWeight: 700, fontSize: 32, padding: "12px 24px 8px", borderRadius: 14, whiteSpace: "nowrap" }}>
          {inp.slice(0, nI)}
        </div>
      ) : null}
      <div style={{ transform: `scale(${rp})`, background: K.red, color: "#fff", fontFamily: K.font, fontWeight: 800, fontSize: 38, padding: "10px 26px 4px", borderRadius: 10, whiteSpace: "nowrap", boxShadow: "0 6px 0 #8E0F04" }}>
        {c.warn ? "✕ " : ""}
        {res}
      </div>
    </div>
  );
};

const KSplitHeads: React.FC<{ t: number }> = ({ t }) => {
  const s2 = SPLIT_HEAD.find((x) => t >= x.t0 && t < x.t1);
  if (!s2) return null;
  const o = fade(t, s2.t0, s2.t1, 0.2) * interpolate(t, [s2.t0 + 0.1, s2.t0 + 0.4], [0, 1], clamp);
  const st: React.CSSProperties = { position: "absolute", top: 40, fontFamily: K.font, fontWeight: 800, fontSize: 28, padding: "8px 18px 3px", borderRadius: 10, boxShadow: "0 6px 18px rgba(0,0,0,0.35)" };
  return (
    <div style={{ opacity: o }}>
      <div style={{ ...st, left: 520, transform: "translateX(-100%)", background: "#F4F4F6", color: K.ink }}>the control</div>
      <div style={{ ...st, left: 560, background: K.red, color: "#fff" }}>the result</div>
    </div>
  );
};

const KSlowMo: React.FC<{ t: number }> = ({ t }) => {
  const w = SLOWMO.find(([a, b]) => t >= a && t < b);
  if (!w) return null;
  return (
    <div style={{ position: "absolute", left: 50, top: 50, opacity: fade(t, w[0], w[1], 0.25), display: "flex", alignItems: "center", gap: 12, background: "rgba(20,20,24,0.85)", borderRadius: 12, padding: "10px 20px 6px", fontFamily: K.font, fontWeight: 800, fontSize: 30, color: "#fff" }}>
      <div style={{ width: 14, height: 14, borderRadius: 7, background: K.red, marginTop: -4, opacity: 0.5 + 0.5 * Math.sin(t * 6) }} />
      slow motion
    </div>
  );
};

/** rounded card holding a Typed block (light or dark) */
const KCardBox: React.FC<{ t: number; t0: number; t1: number; tone: "light" | "dark"; top?: number; bottom?: number; h: number; lines: Run[][]; size: number }> = ({ t, t0, t1, tone, top, bottom, h, lines, size }) => {
  const o = fade(t, t0, t1, 0.2);
  if (o <= 0) return null;
  const p = interpolate(t, [t0, t0 + 0.25], [0.7, 1], { ...clamp, easing: (x) => 1 + 2.2 * Math.pow(x - 1, 3) + 1.2 * Math.pow(x - 1, 2) });
  return (
    <div style={{ position: "absolute", left: 70, right: 70, top, bottom, height: h, opacity: o, transform: `scale(${p})`, borderRadius: 26, overflow: "hidden", boxShadow: "0 18px 44px rgba(0,0,0,0.4)", background: tone === "light" ? "rgba(240,240,243,0.97)" : "rgba(20,20,24,0.94)" }}>
      <Typed lines={lines} start={outF(t0) + 4} size={size} y={(h - lines.length * size * 1.16) / 2 + 4} color={tone === "light" ? K.ink : "#fff"} cps={26} />
    </div>
  );
};

const KHero: React.FC<{ tOut: number }> = ({ tOut }) => {
  if (tOut > V3_STARTS[1]) return null;
  return (
    <AbsoluteFill style={{ opacity: interpolate(tOut, [V3_STARTS[1] - 0.25, V3_STARTS[1]], [1, 0], clamp) }}>
      <Typed lines={[[{ t: "tonnes of steel." }], [{ t: "moved by " }, { t: "oil.", hl: "box" }]]} start={8} size={80} y={70} color="#fff" shadow cps={22} cursorUntil={Math.round(V3_STARTS[1] * FPS) - 10} />
    </AbsoluteFill>
  );
};

const KTitleCard: React.FC<{ tOut: number; frame: number }> = ({ tOut, frame }) => {
  const t0 = V3_STARTS[1];
  const local = tOut - t0;
  if (local < 0 || local > 3.0) return null;
  const f0 = Math.round(t0 * FPS);
  const up = interpolate(local, [2.45, 2.85], [0, 1], { ...clamp, easing: (x) => x * x * (3 - 2 * x) });
  return (
    <AbsoluteFill style={{ transform: `translateY(${-up * 1080}px)` }}>
      <CardBg tone="light" />
      <Confetti n={20} seed={4} />
      <Pop at={f0 + 2} ox={540} oy={200}>
        <Pixel name="excavator" px={10} x={540} y={200} bob={5} />
      </Pop>
      <FlyWord text="jcb" start={f0 + 6} y={330} size={210} box boxAt={f0 + 26} />
      <Typed lines={[[{ t: "how an excavator" }], [{ t: "actually " }, { t: "works.", hl: "circle" }]]} start={f0 + 24} size={66} y={650} cps={26} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 900, textAlign: "center", fontFamily: K.font, fontWeight: 700, fontSize: 26, letterSpacing: 6, color: "#8A8D96", opacity: interpolate(frame - f0, [30, 45], [0, 1], clamp) }}>
        JUST KNOW IT · ENGINEERING
      </div>
    </AbsoluteFill>
  );
};

const KEight: React.FC<{ tOut: number }> = ({ tOut }) => {
  const a = V3_STARTS[2], b = V3_STARTS[3];
  if (tOut < a || tOut > b) return null;
  const o = fade(tOut, a, b, 0.2);
  const v = Math.round(interpolate(tOut, [a + 0.5, a + 1.5], [0, 8], clamp));
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <div style={{ position: "absolute", left: 250, right: 250, top: 40, height: 210, background: "rgba(20,20,24,0.9)", borderRadius: 24, boxShadow: "0 14px 36px rgba(0,0,0,0.45)" }}>
        <Typed lines={[[{ t: "8", hl: "box" }, { t: " controls." }]]} start={Math.round(a * FPS) + 3} size={62} y={22} color="#fff" cps={22} />
        <CountGrid total={8} value={v} cols={8} cell={44} x={(580 - (8 * 44 + 7 * 8)) / 2} y={130} dark pop={v - 1} />
      </div>
    </AbsoluteFill>
  );
};

const KProgress: React.FC<{ t: number; tOut: number }> = ({ t, tOut }) => {
  const a = V3_STARTS[4], b = V3_STARTS[5];
  if (tOut < a || tOut > b) return null;
  const nums = V3_LABELS.filter((l) => l.n && t >= l.t0);
  const v = nums.length;
  return (
    <div style={{ position: "absolute", left: 40, top: 40, opacity: fade(tOut, a, b, 0.3), background: "rgba(20,20,24,0.86)", borderRadius: 14, padding: "12px 16px", display: "flex", alignItems: "center", gap: 14 }}>
      <div style={{ position: "relative", width: 8 * 22 + 7 * 4, height: 22 }}>
        <CountGrid total={8} value={v} cols={8} cell={22} x={0} y={0} dark pop={v - 1} />
      </div>
      <div style={{ fontFamily: K.font, fontWeight: 800, fontSize: 26, color: "#fff", paddingTop: 3 }}>{v}/8</div>
    </div>
  );
};

const KSpeed: React.FC<{ t: number }> = ({ t }) => {
  if (t < 153.6 || t > 159.4) return null;
  const rabbit = t >= 155.4;
  const t0 = rabbit ? 155.4 : 153.6;
  const p = interpolate(t, [t0, t0 + 0.25], [0.4, 1], { ...clamp, easing: (x) => 1 + 2.2 * Math.pow(x - 1, 3) + 1.2 * Math.pow(x - 1, 2) });
  const word = rabbit ? "high speed" : "low speed";
  const n = typeN(t, t0 + 0.15, 26);
  return (
    <div style={{ position: "absolute", right: 50, top: 50, opacity: fade(t, 153.6, 159.4, 0.25), width: 300, height: 250, background: "rgba(240,240,243,0.97)", borderRadius: 24, boxShadow: "0 14px 36px rgba(0,0,0,0.4)" }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: 300, height: 170, transform: `scale(${p})` }}>
        <Pixel name={rabbit ? "rabbit" : "turtle"} px={rabbit ? 11 : 10} x={150} y={92} bob={4} />
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 180, textAlign: "center", fontFamily: K.font, fontWeight: 800, fontSize: 40, color: K.ink }}>
        <span style={{ background: rabbit ? K.red : "transparent", color: rabbit ? "#fff" : K.ink, padding: "2px 12px 0", borderRadius: 6 }}>{word.slice(0, n)}</span>
      </div>
    </div>
  );
};

const KDisclaimer: React.FC<{ tOut: number }> = ({ tOut }) => {
  const a = OUTRO + 0.3, b = OUTRO + 4.6;
  const o = fade(tOut, a, b, 0.3);
  if (o <= 0) return null;
  const f0 = Math.round(a * FPS);
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <CardBg tone="dark" />
      <Typed lines={[[{ t: "this video is an" }], [{ t: "introduction," }], [{ t: "not " }, { t: "training.", hl: "box" }]]} start={f0 + 4} size={74} y={170} color="#fff" cps={30} />
      <div style={{ position: "absolute", left: 110, right: 110, top: 520, textAlign: "center", fontFamily: K.font, fontWeight: 600, fontSize: 30, lineHeight: 1.45, color: "#C9CBD1", opacity: interpolate(tOut, [a + 1.5, a + 1.9], [0, 1], clamp) }}>
        Learn with a qualified instructor and follow your machine's JCB operator's manual.
        <div style={{ marginTop: 18, fontSize: 24, color: "#8A8D96" }}>Shown: ISO control pattern. The start sequence varies by model. Control colours are a teaching aid.</div>
      </div>
    </AbsoluteFill>
  );
};

const V3_KCARDS = [
  { t0: 71.5, t1: 74.4, tone: "dark" as const, top: 120, h: 200, size: 52, lines: [[{ t: "nothing " }, { t: "moves.", hl: "box" as const }], [{ t: "lever still " }, { t: "up", hl: "circle" as const }]] },
  { t0: 85.9, t1: 89.6, tone: "light" as const, bottom: 70, h: 200, size: 56, lines: [[{ t: "only the " }, { t: "top", hl: "box" as const }, { t: " turns." }], [{ t: "tracks stay " }, { t: "still", hl: "circle" as const }]] },
  { t0: 20.8, t1: 23.5, tone: "light" as const, bottom: 60, h: 190, size: 54, lines: [[{ t: "ganpati bappa", hl: "circle" as const }], [{ t: "+ a retro " }, { t: "radio", hl: "box" as const }]] },
];

export const JcbDocV3: React.FC = () => {
  useFonts();
  usePoppins();
  const frame = useCurrentFrame();
  const { width: size } = useVideoConfig();
  const tOut = frame / FPS;
  const { i, ts: t, local } = v3Map(tOut);
  const segLen = V3_EDL[i][1] - V3_EDL[i][0];
  const fi = Math.max(0, Math.min(Math.round(t * FPS), V2_FRAMES - 1));
  const rec = anchors[fi];
  const ext = EXTERIOR.some(([a, b]) => t >= a && t < b) ? 1 : 0;
  const half = size / 2;
  const wmO = interpolate(tOut, [V3_STARTS[2], V3_STARTS[2] + 0.5], [0, 1], clamp) * interpolate(tOut, [OUTRO + 0.3, OUTRO + 0.7], [1, 0], clamp);
  // hard cuts like the reference; only the cut into the outro keeps a short dip
  const dip = i === V3_EDL.length - 1 ? Math.max(0, 1 - local / 0.12) : i === V3_EDL.length - 2 ? Math.max(0, 1 - (segLen - local) / 0.12) : 0;
  const fadeIn = interpolate(tOut, [0, 0.4], [1, 0], clamp);
  const fadeOut = interpolate(tOut, [V3_FRAMES / FPS - 0.35, V3_FRAMES / FPS], [0, 1], clamp);
  const endStart = Math.round((OUTRO + 4.5) * FPS);
  // the disclaimer and end cards are opaque: no footage needed underneath
  const covered = (tOut >= OUTRO + 0.61 && tOut <= OUTRO + 4.29) || frame >= endStart;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {covered ? null : <Frame fi={fi} size={size} dir="jcb3/frames" />}
      <Dust t={t} size={size} show={ext * 0.8} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 46%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.4) 100%)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(60,40,15,0.06), rgba(23,25,28,0.08))", mixBlendMode: "multiply" }} />
      {V3_LABELS.map((l, k) => {
        if (!rec || t < l.t0 - 0.05 || t > l.t1 + 0.05) return null;
        const keys = Array.isArray(l.a) ? l.a : [l.a];
        const panel = l.panel ?? "a";
        const src = rec.split ? rec[panel] : rec.a;
        const pts = keys.map((kk) => src?.[kk]).filter(Boolean) as XY[];
        const box: [number, number, number, number] = rec.split ? (panel === "a" ? [0, 0, half, size] : [half, 0, half, size]) : [0, 0, size, size];
        return <KLabel key={k} l={l} t={t} pts={pts} box={box} />;
      })}
      <KSplitHeads t={t} />
      <KSlowMo t={t} />
      {CHIPS.map((c, k) => <KChip key={k} c={c} t={t} />)}
      {V3_KCARDS.map((c, k) => <KCardBox key={k} t={t} {...c} />)}
      <KHero tOut={tOut} />
      <KEight tOut={tOut} />
      <KProgress t={t} tOut={tOut} />
      <KSpeed t={t} />
      <Watermark size={size} o={wmO} />
      <AbsoluteFill style={{ background: "#000", opacity: Math.max(dip, fadeIn) }} />
      <KTitleCard tOut={tOut} frame={frame} />
      <KDisclaimer tOut={tOut} />
      {frame >= endStart ? <EndCardK start={endStart} clickAt={endStart + 50} /> : null}
      <AbsoluteFill style={{ background: "#000", opacity: fadeOut }} />
    </AbsoluteFill>
  );
};
