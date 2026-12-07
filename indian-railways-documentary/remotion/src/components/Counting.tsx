import React from "react";
import { AbsoluteFill, useCurrentFrame, interpolate } from "remotion";
import { C, FONT, W, H, easeOut, easeInOut, clamp01 } from "../theme";

type Anchor = [number, number, number];

const Num: React.FC<{ v: number; color: string; size?: number; flash?: number }> = ({ v, color, size = 120, flash = 0 }) => (
  <div
    style={{
      fontFamily: FONT,
      fontWeight: 700,
      fontSize: size,
      lineHeight: 1,
      color,
      fontVariantNumeric: "tabular-nums",
      textShadow: `0 0 ${18 * flash}px ${color}`,
    }}
  >
    {String(v).padStart(2, "0")}
  </div>
);

/** "=" / "≠" drawn as SVG (the Hind font has no ≠ glyph). */
const Cmp: React.FC<{ equal: boolean; color: string; size: number }> = ({ equal, color, size }) => (
  <svg width={size} height={size} viewBox="0 0 100 100" style={{ display: "block" }}>
    <rect x={14} y={30} width={72} height={10} rx={4} fill={color} />
    <rect x={14} y={60} width={72} height={10} rx={4} fill={color} />
    {equal ? null : <rect x={45} y={8} width={10} height={84} rx={4} fill={color} transform="rotate(28 50 50)" />}
  </svg>
);

const StatusPill: React.FC<{ clear: boolean; size?: number }> = ({ clear, size = 40 }) => (
  <div
    style={{
      display: "inline-flex",
      alignItems: "center",
      gap: 14,
      padding: `${size * 0.3}px ${size * 0.7}px ${size * 0.18}px`,
      borderRadius: 999,
      background: clear ? "rgba(43,212,125,0.16)" : "rgba(255,75,62,0.16)",
      border: `3px solid ${clear ? C.clear : C.occupied}`,
      fontFamily: FONT,
      fontWeight: 700,
      fontSize: size,
      letterSpacing: 3,
      color: clear ? C.clear : C.occupied,
    }}
  >
    <span
      style={{
        width: size * 0.42,
        height: size * 0.42,
        borderRadius: 99,
        background: clear ? C.clear : C.occupied,
        display: "inline-block",
        marginTop: -size * 0.12,
      }}
    />
    {clear ? "CLEAR" : "OCCUPIED"}
  </div>
);

/** SH05 overlay: Point A / Point B pins on the 3D track and live IN / OUT counts. */
export const SectionCount: React.FC<{
  A: Anchor[];
  B: Anchor[];
  counts: { in: number; out: number }[];
  total: number;
}> = ({ A, B, counts, total }) => {
  const f = useCurrentFrame();
  const i = Math.min(counts.length - 1, f);
  const c = counts[i];
  const prev = counts[Math.max(0, i - 4)];
  const occupied = c.in !== c.out;
  const a = A[i];
  const b = B[i];
  const ax = a[0] * W, ay = a[1] * H, bx = b[0] * W, by = b[1] * H;
  const intro = easeOut(f / 18);
  const flashIn = c.in !== prev.in ? 1 : 0;
  const flashOut = c.out !== prev.out ? 1 : 0;
  const col = occupied ? C.occupied : C.clear;
  const pin = (x: number, y: number, label: string, sub: string, right: boolean) => (
    <>
      <svg width={W} height={H} style={{ position: "absolute" }}>
        <line x1={x} y1={y} x2={x} y2={y - 150} stroke="#fff" strokeWidth={3} />
        <circle cx={x} cy={y} r={12} fill="none" stroke="#fff" strokeWidth={3} />
        <circle cx={x} cy={y} r={5} fill="#fff" />
      </svg>
      <div
        style={{
          position: "absolute",
          left: right ? undefined : x - 10,
          right: right ? W - x - 10 : undefined,
          top: y - 238,
          background: C.panel,
          padding: "10px 18px 6px",
          borderRadius: 6,
          fontFamily: FONT,
          color: C.text,
          border: "2px solid rgba(255,255,255,0.25)",
        }}
      >
        <div style={{ fontWeight: 700, fontSize: 32, letterSpacing: 2 }}>{label}</div>
        <div style={{ fontWeight: 600, fontSize: 24, color: C.dim }}>{sub}</div>
      </div>
    </>
  );
  return (
    <AbsoluteFill style={{ opacity: intro }}>
      {/* monitored section highlight along the track */}
      <svg width={W} height={H} style={{ position: "absolute" }}>
        <line x1={ax} y1={ay} x2={bx} y2={by} stroke={col} strokeWidth={14} opacity={0.35} strokeLinecap="round" />
        <line x1={ax} y1={ay} x2={bx} y2={by} stroke={col} strokeWidth={4} strokeDasharray="18 14" opacity={0.9} />
      </svg>
      {pin(ax, ay, "POINT A · ENTRY", `IN count ${c.in}`, false)}
      {pin(bx, by, "POINT B · EXIT", `OUT count ${c.out}`, true)}
      {/* counter panel */}
      <div
        style={{
          position: "absolute",
          top: 210,
          left: 60,
          right: 60,
          background: "rgba(8,12,18,0.82)",
          borderRadius: 16,
          border: "2px solid rgba(255,255,255,0.14)",
          padding: "26px 34px 22px",
          fontFamily: FONT,
          color: C.text,
        }}
      >
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end" }}>
          <div>
            <div style={{ fontSize: 26, fontWeight: 600, color: C.dim, letterSpacing: 2 }}>IN · POINT A</div>
            <Num v={c.in} color={C.accent} flash={flashIn} />
          </div>
          <div style={{ paddingBottom: 30 }}>
            <Cmp equal={!occupied} color={occupied ? C.occupied : C.clear} size={80} />
          </div>
          <div style={{ textAlign: "right" }}>
            <div style={{ fontSize: 26, fontWeight: 600, color: C.dim, letterSpacing: 2 }}>OUT · POINT B</div>
            <Num v={c.out} color={C.accent} flash={flashOut} />
          </div>
        </div>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginTop: 16 }}>
          <div style={{ fontSize: 26, fontWeight: 600, color: C.dim }}>
            TRAIN: 8-car Vande Bharat · {total} axles
          </div>
          <StatusPill clear={!occupied} size={34} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** Evaluator interface for the safety-logic demo (fully graphic, illustrative numbers). */
export const Evaluator: React.FC<{ inTarget: number; outTarget: number; dur: number }> = ({ inTarget, outTarget, dur }) => {
  const f = useCurrentFrame();
  const tCount = easeInOut((f - 10) / 45);
  const vin = Math.round(inTarget * tCount);
  const vout = Math.round(outTarget * easeInOut((f - 16) / 45));
  const done = f > 62;
  const match = inTarget === outTarget;
  const clear = done && match;
  const fadeIn = easeOut(f / 10);
  const fadeOut = 1 - clamp01((f - (dur - 8)) / 8);
  const resultT = easeOut((f - 64) / 12);
  const card = (label: string, v: number, sub: string) => (
    <div
      style={{
        flex: 1,
        background: "rgba(255,255,255,0.04)",
        border: "2px solid rgba(255,255,255,0.12)",
        borderRadius: 14,
        padding: "24px 26px 18px",
      }}
    >
      <div style={{ fontSize: 26, color: C.dim, fontWeight: 600, letterSpacing: 2 }}>{label}</div>
      <Num v={v} color="#fff" size={150} />
      <div style={{ fontSize: 24, color: C.dim, fontWeight: 600 }}>{sub}</div>
    </div>
  );
  return (
    <AbsoluteFill
      style={{
        opacity: fadeIn * fadeOut,
        background: "radial-gradient(ellipse at 50% 35%, #142233 0%, #0A0F16 60%, #05080C 100%)",
        fontFamily: FONT,
        color: C.text,
      }}
    >
      {/* fine grid */}
      <AbsoluteFill
        style={{
          backgroundImage:
            "linear-gradient(rgba(255,255,255,0.035) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.035) 1px, transparent 1px)",
          backgroundSize: "54px 54px",
        }}
      />
      <div style={{ position: "absolute", top: 380, left: 70, right: 70 }}>
        <div style={{ fontSize: 30, fontWeight: 600, letterSpacing: 4, color: C.accent }}>AXLE COUNTER EVALUATOR</div>
        <div style={{ fontSize: 26, fontWeight: 600, color: C.dim, marginTop: 6 }}>
          Compares axles counted in and out of one track section
        </div>
        {/* schematic */}
        <svg width={940} height={160} style={{ marginTop: 40 }}>
          <line x1={30} y1={80} x2={910} y2={80} stroke="#6B7685" strokeWidth={6} />
          {[...Array(23)].map((_, k) => (
            <line key={k} x1={40 + k * 39} y1={64} x2={40 + k * 39} y2={96} stroke="#3A4452" strokeWidth={6} />
          ))}
          <rect x={170} y={66} width={600} height={28} fill={clear ? C.clear : done ? C.occupied : C.amber} opacity={0.28} />
          {[
            [170, "A · IN"],
            [770, "B · OUT"],
          ].map(([x, l]) => (
            <g key={String(l)}>
              <rect x={(x as number) - 16} y={86} width={32} height={22} rx={4} fill="#111" stroke="#fff" strokeWidth={2} />
              <text x={x as number} y={144} fill="#fff" fontSize={26} fontWeight={700} textAnchor="middle" fontFamily="Hind">
                {l as string}
              </text>
            </g>
          ))}
        </svg>
        <div style={{ display: "flex", gap: 28, marginTop: 34, alignItems: "stretch" }}>
          {card("IN COUNT", vin, "Detection point A")}
          <div style={{ display: "flex", alignItems: "center", opacity: done ? 1 : 0.25 }}>
            <Cmp equal={!done || match} color={done ? (match ? C.clear : C.occupied) : "#fff"} size={100} />
          </div>
          {card("OUT COUNT", vout, "Detection point B")}
        </div>
        <div
          style={{
            marginTop: 34,
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            fontSize: 28,
            fontWeight: 600,
            color: C.dim,
            background: "rgba(255,255,255,0.04)",
            borderRadius: 12,
            padding: "18px 24px 12px",
          }}
        >
          <span>EQUIPMENT HEALTH</span>
          <span style={{ color: C.clear }}>● OK</span>
        </div>
        <div
          style={{
            marginTop: 44,
            textAlign: "center",
            opacity: resultT,
            transform: `translateY(${interpolate(resultT, [0, 1], [20, 0])}px)`,
          }}
        >
          <div style={{ fontSize: 28, color: C.dim, fontWeight: 600, letterSpacing: 3, marginBottom: 14 }}>
            SECTION STATUS
          </div>
          <StatusPill clear={clear} size={64} />
          <div style={{ fontSize: 32, fontWeight: 600, marginTop: 30, lineHeight: 1.35, color: C.text }}>
            {match
              ? "Counts match and equipment is healthy → section can be shown clear"
              : "Counts differ (or a fault is detected) → section is NOT shown clear"}
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
