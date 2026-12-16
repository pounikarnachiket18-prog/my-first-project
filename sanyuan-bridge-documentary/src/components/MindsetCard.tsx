/**
 * Callout labels in the style of the user's "mindset mode india" reel: heavy lowercase Poppins
 * typed on with a blinking cursor, red highlight boxes, hand-drawn red circles, red ink, on
 * light-grey (day), black (night) or red cards that pop in with an overshoot, plus a small burst
 * of pixel confetti on the opening and closing labels. The words are the reference's, unchanged
 * (only shown in lowercase); emphasis choices live in data/cards.ts.
 */
import React from "react";
import { Easing, interpolate, random, spring, useCurrentFrame } from "remotion";
import { KFONT } from "../fonts";
import { CardSpec } from "../data/cards";
import anchors from "../data/anchors.json";

const FPS = 30;
const W = 720;
const H = 1280;
const ANCH = anchors as unknown as Record<string, Record<string, [number, number, number]>>;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const c01 = (x: number) => Math.max(0, Math.min(1, x));

export const MM = { red: "#E8331F", ink: "#141418", light: "#F2F2F4" };

const TONES = {
  light: { bg: "linear-gradient(160deg, #F7F7F9 0%, #E6E7EB 100%)", fg: MM.ink, sub: "#5A5C63", cursor: MM.ink },
  dark: { bg: "linear-gradient(160deg, #2A2B31 0%, #141418 100%)", fg: "#F4F4F6", sub: "#A7A9B1", cursor: "#F4F4F6" },
  red: { bg: "linear-gradient(160deg, #F0472F 0%, #D42A17 100%)", fg: "#FFFFFF", sub: "#FFE3DE", cursor: "#FFFFFF" },
};

type Seg = { t: string; kind?: "box" | "circle" | "red" };

// split a line into plain and emphasised runs (first match of each emphasis word)
function segments(text: string, hl: { word: string; kind: Seg["kind"] }[]): Seg[] {
  let segs: Seg[] = [{ t: text }];
  for (const h of hl) {
    const next: Seg[] = [];
    let done = false;
    for (const s of segs) {
      const i = s.kind || done ? -1 : s.t.indexOf(h.word);
      if (i < 0) {
        next.push(s);
        continue;
      }
      done = true;
      if (i > 0) next.push({ t: s.t.slice(0, i) });
      next.push({ t: h.word, kind: h.kind });
      if (i + h.word.length < s.t.length) next.push({ t: s.t.slice(i + h.word.length) });
    }
    segs = next;
  }
  return segs;
}

const Line: React.FC<{
  segs: Seg[];
  shown: number; // characters typed so far
  frame: number;
  doneFrame: (endIdx: number) => number;
  size: number;
  weight: number;
  color: string;
  cursor: string | null;
  scrambleUntil: number;
  seed: string;
}> = ({ segs, shown, frame, doneFrame, size, weight, color, cursor, scrambleUntil, seed }) => {
  let idx = 0;
  const total = segs.reduce((a, s) => a + s.t.length, 0);
  const caretAt = Math.min(shown, total);
  return (
    <div style={{ position: "relative", whiteSpace: "pre", fontSize: size, fontWeight: weight, color, lineHeight: 1.16, letterSpacing: "-0.015em" }}>
      {segs.map((s, si) => {
        const start = idx;
        idx += s.t.length;
        const vis = Math.max(0, Math.min(s.t.length, shown - start));
        const h = vis === s.t.length ? c01((frame - doneFrame(idx) - 3) / 8) : 0;
        const e = Easing.out(Easing.cubic)(h);
        const chars = Array.from(s.t.toLowerCase()).map((ch, ci) => {
          const show = ci < vis;
          let c = ch;
          if (show && /[0-9]/.test(ch) && frame < scrambleUntil) c = String(Math.floor(random(`${seed}-${start + ci}-${Math.floor(frame / 2)}`) * 10));
          const caret =
            cursor && start + ci === caretAt - 1 ? (
              <span
                style={{
                  position: "absolute",
                  right: -size * 0.12,
                  top: size * 0.12,
                  width: Math.max(2.5, size * 0.07),
                  height: size * 0.92,
                  background: cursor,
                }}
              />
            ) : null;
          return (
            <span key={ci} style={{ position: "relative", color: show ? undefined : "transparent" }}>
              {c}
              {caret}
            </span>
          );
        });
        if (!s.kind) return <span key={si}>{chars}</span>;
        if (s.kind === "red") return <span key={si} style={{ color: h > 0 ? MM.red : undefined }}>{chars}</span>;
        if (s.kind === "box")
          return (
            <span key={si} style={{ position: "relative", display: "inline-block", margin: `0 ${size * 0.08}px`, color: h > 0.35 ? "#fff" : undefined }}>
              <span
                style={{
                  position: "absolute",
                  left: -size * 0.09,
                  right: -size * 0.09,
                  top: size * 0.1,
                  bottom: size * 0.0,
                  background: MM.red,
                  borderRadius: size * 0.08,
                  transformOrigin: "left center",
                  transform: `scaleX(${e})`,
                }}
              />
              <span style={{ position: "relative" }}>{chars}</span>
            </span>
          );
        // hand-drawn circle
        return (
          <span key={si} style={{ position: "relative", display: "inline-block" }}>
            <span style={{ color: h > 0 ? MM.red : undefined }}>{chars}</span>
            <svg
              viewBox="0 0 100 50"
              preserveAspectRatio="none"
              style={{ position: "absolute", left: "-12%", top: "-14%", width: "124%", height: "128%", overflow: "visible" }}
            >
              <path
                d="M58,6 C88,4 99,16 97,27 C95,40 72,47 48,46 C22,45 3,37 3,25 C3,12 24,4 50,5 C60,5 70,7 76,10"
                fill="none"
                stroke={MM.red}
                strokeWidth={2.6}
                vectorEffect="non-scaling-stroke"
                strokeLinecap="round"
                pathLength={1}
                strokeDasharray={1}
                strokeDashoffset={1 - e}
              />
            </svg>
          </span>
        );
      })}
    </div>
  );
};

// a few pixel squares bursting from the card (opening and closing labels only)
const Burst: React.FC<{ f: number; seed: string; w: number; h: number }> = ({ f, seed, w, h }) => {
  if (f > 30) return null;
  const cols = [MM.red, "#2B5BE0", "#F5B700", "#1BAA5A", MM.ink];
  return (
    <>
      {Array.from({ length: 14 }, (_, i) => {
        const r = (k: number) => random(`${seed}-b${i}-${k}`);
        const ang = r(1) * Math.PI * 2;
        const p = Easing.out(Easing.cubic)(c01(f / 22));
        const d = (60 + r(2) * 90) * p;
        const s = 6 + r(3) * 7;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: w / 2 + Math.cos(ang) * (w / 2 + d) - s / 2,
              top: h / 2 + Math.sin(ang) * (h / 2 + d * 0.8) + f * f * 0.03 - s / 2,
              width: s,
              height: s,
              background: cols[i % cols.length],
              opacity: 1 - c01((f - 14) / 16),
              transform: `rotate(${f * (r(4) - 0.5) * 18}deg)`,
            }}
          />
        );
      })}
    </>
  );
};

export const MindsetCard: React.FC<{ spec: CardSpec }> = ({ spec }) => {
  const frame = useCurrentFrame();
  const f0 = Math.round(spec.in * FPS);
  const f1 = Math.round(spec.out * FPS);
  if (frame < f0 || frame > f1) return null;
  const f = frame - f0;
  const left = f1 - frame;
  const tone = TONES[spec.tone ?? "light"];
  const hl = spec.hl ?? [];

  const tSegs = segments(spec.title, hl.filter((h) => h.in === "title"));
  const sSegs = spec.sub ? segments(spec.sub, hl.filter((h) => h.in === "sub")) : [];

  // typing: title at 26 chars/s from frame 5, then the sub line at 34 chars/s
  const T_CPS = 26 / FPS;
  const S_CPS = 34 / FPS;
  const tStart = f0 + 5;
  const tShown = Math.max(0, Math.floor((frame - tStart) * T_CPS));
  const tDone = tStart + spec.title.length / T_CPS;
  const sStart = tDone + 4;
  const sShown = spec.sub ? Math.max(0, Math.floor((frame - sStart) * S_CPS)) : 0;
  const typingSub = spec.sub ? frame >= sStart : false;
  const blink = Math.floor(frame / 9) % 2 === 0;
  const allDone = spec.sub ? sShown >= spec.sub.length : tShown >= spec.title.length;
  const cursorOn = allDone ? blink : true;
  const scrEnd = f0 + 10 + Math.round((spec.scramble ?? 0) * FPS);

  // size to stay inside the frame
  const maxW = W - spec.x - 34;
  const titleSize = Math.min(44, (maxW - 46) / (spec.title.length * 0.6), spec.sub ? (maxW - 46) / (spec.sub.length * 0.6 * 0.6) : 99);
  const subSize = Math.max(20, Math.min(25, titleSize * 0.6));
  const padX = 18;
  const padY = 10;
  const cardH = titleSize * 1.16 + (spec.sub ? subSize * 1.16 + 4 : 0) + padY * 2;
  const cardW = Math.min(
    maxW,
    Math.max(spec.title.length * titleSize * 0.6, spec.sub ? spec.sub.length * subSize * 0.6 : 0) + padX * 2 + 10
  );

  const pop = spring({ frame: f, fps: FPS, config: { damping: 11, stiffness: 170 } });
  const out = interpolate(left, [0, 6], [0, 1], clamp);
  const scale = (0.6 + 0.4 * pop) * (0.92 + 0.08 * out);
  const rot = (1 - pop) * -5;

  // red leader to the 3D anchor, ending in a hand-drawn circle
  const a = ANCH[spec.id]?.[String(frame)];
  let leader: React.ReactNode = null;
  if (a && a[2] > 0) {
    const ax = a[0] * W;
    const ay = a[1] * H;
    const bx = spec.x + 16;
    const by = spec.y + cardH;
    if (ax > 12 && ax < W - 12 && ay > by + 30 && ay < H - 120) {
      const draw = interpolate(f, [8, 18], [0, 1], { ...clamp, easing: Easing.out(Easing.quad) });
      const ring = interpolate(f, [15, 27], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
      const ex = bx + (ax - bx) * draw;
      const ey = by + (ay - by) * draw;
      const r = 17;
      leader = (
        <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
          <line x1={bx} y1={by} x2={ex} y2={ey} stroke={MM.red} strokeWidth={3} strokeLinecap="round" />
          <circle cx={bx} cy={by} r={4.5} fill={MM.red} />
          <path
            d={`M${ax + r * 0.2},${ay - r} C${ax + r * 1.4},${ay - r * 0.95} ${ax + r * 1.25},${ay + r} ${ax},${ay + r * 0.95} C${ax - r * 1.3},${ay + r * 0.9} ${ax - r * 1.2},${ay - r * 1.05} ${ax + r * 0.5},${ay - r * 0.85}`}
            fill="none"
            stroke={MM.red}
            strokeWidth={3}
            strokeLinecap="round"
            pathLength={1}
            strokeDasharray={1}
            strokeDashoffset={1 - ring}
          />
          <circle cx={ax} cy={ay} r={4 * ring} fill={MM.red} stroke="#fff" strokeWidth={1.5} />
        </svg>
      );
    }
  }

  const burst = spec.id === "C1" || spec.id === "C14";

  return (
    <div style={{ position: "absolute", inset: 0, opacity: out }}>
      {leader}
      <div
        style={{
          position: "absolute",
          left: spec.x,
          top: spec.y,
          width: cardW,
          height: cardH,
          transformOrigin: "16px 100%",
          transform: `scale(${scale}) rotate(${rot}deg)`,
          fontFamily: KFONT,
        }}
      >
        {burst ? <Burst f={f} seed={spec.id} w={cardW} h={cardH} /> : null}
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: tone.bg,
            borderRadius: 14,
            boxShadow: "0 10px 26px rgba(0,0,0,0.35), 0 2px 6px rgba(0,0,0,0.25)",
          }}
        />
        <div style={{ position: "absolute", left: padX, top: padY }}>
          <Line
            segs={tSegs}
            shown={tShown}
            frame={frame}
            doneFrame={(i) => tStart + i / T_CPS}
            size={titleSize}
            weight={800}
            color={tone.fg}
            cursor={!typingSub && cursorOn ? tone.cursor : null}
            scrambleUntil={scrEnd}
            seed={spec.id}
          />
          {spec.sub ? (
            <div style={{ marginTop: 4 }}>
              <Line
                segs={sSegs}
                shown={sShown}
                frame={frame}
                doneFrame={(i) => sStart + i / S_CPS}
                size={subSize}
                weight={700}
                color={tone.sub}
                cursor={typingSub && cursorOn ? tone.cursor : null}
                scrambleUntil={0}
                seed={spec.id + "s"}
              />
            </div>
          ) : null}
        </div>
      </div>
    </div>
  );
};
