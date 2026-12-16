import React from "react";
import { interpolate, random, useCurrentFrame, Easing } from "remotion";
import { FONT } from "../fonts";
import { ACCENT, CardSpec } from "../data/cards";
import anchors from "../data/anchors.json";

const FPS = 30;
const W = 720;
const H = 1280;
const ANCH = anchors as unknown as Record<string, Record<string, [number, number, number]>>;

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// Type-on with digit scramble: characters appear one per frame; digits keep rolling until
// the scramble window ends, then settle on the reference value.
function typed(text: string, f: number, start: number, scrambleEnd: number, seed: string) {
  const n = Math.max(0, Math.floor((f - start) * 1.15));
  let out = "";
  for (let i = 0; i < Math.min(n, text.length); i++) {
    const ch = text[i];
    if (/[0-9]/.test(ch) && f < scrambleEnd) {
      out += String(Math.floor(random(`${seed}-${i}-${Math.floor(f / 2)}`) * 10));
    } else {
      out += ch;
    }
  }
  return out;
}

export const Card: React.FC<{ spec: CardSpec }> = ({ spec }) => {
  const frame = useCurrentFrame();
  const f0 = Math.round(spec.in * FPS);
  const f1 = Math.round(spec.out * FPS);
  if (frame < f0 || frame > f1) return null;
  const f = frame - f0;
  const left = f1 - frame;
  const accent = ACCENT[spec.accent];

  const bar = interpolate(f, [0, 6], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const open = interpolate(f, [3, 12], [0, 100], { ...clamp, easing: Easing.out(Easing.cubic) });
  const outA = interpolate(left, [0, 7], [0, 1], clamp);
  const glitch = left < 7 ? (random(`g-${spec.id}-${frame}`) - 0.5) * 10 : 0;

  const scrEnd = f0 + 8 + Math.round((spec.scramble ?? 0) * FPS);
  const title = typed(spec.title, frame, f0 + 6, scrEnd, spec.id);
  const subStart = f0 + 6 + Math.ceil(spec.title.length / 1.15) - 4;
  const sub = spec.sub ? typed(spec.sub, frame, subStart, 0, spec.id + "s") : "";

  // size the title so the panel stays inside the frame
  const maxW = W - spec.x - 60;
  const titleSize = Math.min(40, maxW / (spec.title.length * 0.7));
  const panelH = spec.sub ? titleSize * 1.18 + 34 : titleSize * 1.18 + 18;

  // leader line to the anchor projected from the 3D scene
  const a = ANCH[spec.id]?.[String(frame)];
  const bx = spec.x + 2.5;
  const by = spec.y + panelH;
  let leader: React.ReactNode = null;
  if (a && a[2] > 0) {
    const ax = a[0] * W;
    const ay = a[1] * H;
    const onScreen = ax > 12 && ax < W - 12 && ay > by + 30 && ay < H - 120;
    if (onScreen) {
      const draw = interpolate(f, [8, 18], [0, 1], { ...clamp, easing: Easing.out(Easing.quad) });
      const ring = interpolate(f, [14, 22], [0, 1], { ...clamp, easing: Easing.out(Easing.back(2)) });
      const pulse = 1 + 0.25 * Math.sin((frame / FPS) * Math.PI * 2 * 1.2);
      const ex = bx + (ax - bx) * draw;
      const ey = by + (ay - by) * draw;
      leader = (
        <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
          <line x1={bx} y1={by} x2={ex} y2={ey} stroke="rgba(255,255,255,0.85)" strokeWidth={1.6} />
          <circle cx={ax} cy={ay} r={9 * ring * pulse} fill="none" stroke={accent} strokeOpacity={0.55} strokeWidth={1.5} />
          <circle cx={ax} cy={ay} r={6 * ring} fill="none" stroke="white" strokeWidth={2} />
          <circle cx={ax} cy={ay} r={2.2 * ring} fill="white" />
        </svg>
      );
    }
  }

  return (
    <div style={{ position: "absolute", inset: 0, opacity: outA, transform: `translateX(${glitch}px)` }}>
      {leader}
      <div style={{ position: "absolute", left: spec.x, top: spec.y, height: panelH, display: "flex" }}>
        <div
          style={{
            width: 5,
            height: panelH,
            background: accent,
            boxShadow: `0 0 10px ${accent}, 0 0 3px ${accent}`,
            transform: `scaleY(${bar})`,
            transformOrigin: "top",
          }}
        />
        <div
          style={{
            height: panelH,
            background: "linear-gradient(90deg, rgba(12,15,20,0.84), rgba(12,15,20,0.72))",
            clipPath: `inset(0 ${100 - open}% 0 0)`,
            padding: spec.sub ? "8px 22px 0 16px" : "6px 22px 0 16px",
            boxSizing: "border-box",
            whiteSpace: "nowrap",
            fontFamily: FONT,
          }}
        >
          <div
            style={{
              fontSize: titleSize,
              fontWeight: 700,
              color: "#F4EEE4",
              lineHeight: 1.12,
              letterSpacing: 0.4,
              minWidth: spec.title.length * titleSize * 0.66,
            }}
          >
            {title}
          </div>
          {spec.sub ? (
            <div style={{ fontSize: 14, fontWeight: 600, color: "#D6D1C8", letterSpacing: 2.2, marginTop: 1 }}>{sub}</div>
          ) : null}
        </div>
      </div>
    </div>
  );
};
