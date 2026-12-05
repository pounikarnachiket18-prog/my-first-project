import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { H, T, W, camAt, project, smooth } from "./timeline";
import { CUT_LEN, cutAnchors, cutCamAt } from "./cutaway";
import { FR, HI, IN, OS } from "./fonts";

const RED = "#d4161c";
const clampOpts = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// ---------------- subtitles (Hindi + English) ----------------
export const SUBS: { from: number; to: number; hi: string; en: string }[] = [
  { from: 4, to: 80, hi: "रफ़्तार से दौड़ती भारतीय रेल…", en: "Indian Railways, racing at full speed…" },
  { from: 82, to: 158, hi: "पर डिब्बों के बीच छुपा है एक अहम हिस्सा।", en: "…but a vital part hides between the coaches." },
  { from: 162, to: 300, hi: "हर डिब्बे के दोनों सिरों पर लगे होते हैं ये गोल पुर्ज़े।", en: "Both ends of every coach carry these round parts." },
  { from: 304, to: 448, hi: "इन्हें कहते हैं — साइड बफर।", en: "They are called side buffers." },
  { from: 452, to: 628, hi: "ट्रेन चलते, ब्रेक लगते या रुकते समय डिब्बे एक-दूसरे पर ज़ोर डालते हैं।", en: "When a train starts, brakes or stops, the coaches push against each other." },
  { from: 632, to: 838, hi: "बफर ये झटका सोख लेते हैं, ताकि डिब्बे आपस में न टकराएँ।", en: "Buffers soak up that jolt, so the coaches don't slam together." },
  { from: 846, to: 965, hi: "अंदर होती है एक मज़बूत कम्प्रेशन स्प्रिंग।", en: "Inside sits a strong compression spring." },
  { from: 968, to: 1150, hi: "धक्का लगते ही पिस्टन रॉड अंदर जाती है, स्प्रिंग दबती है… और फिर डिब्बे को वापस धकेल देती है।", en: "On impact the piston rod slides in, the spring compresses… then pushes the coach back." },
];

export const Subtitles: React.FC = () => {
  const f = useCurrentFrame();
  const s = SUBS.find((x) => f >= x.from && f <= x.to);
  if (!s) return null;
  const o = Math.min(smooth((f - s.from) / 6), smooth((s.to - f) / 6));
  const y = interpolate(f - s.from, [0, 8], [14, 0], clampOpts);
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 250 }}>
      <div style={{ opacity: o, transform: `translateY(${y}px)`, textAlign: "center", width: 940 }}>
        <div
          style={{
            fontFamily: HI,
            fontWeight: 800,
            fontSize: 58,
            lineHeight: 1.25,
            color: "#fff",
            textShadow: "0 3px 14px rgba(0,0,0,0.85), 0 0 3px rgba(0,0,0,0.9)",
          }}
        >
          {s.hi}
        </div>
        <div style={{ fontFamily: IN, fontWeight: 400, fontSize: 30, marginTop: 10, color: "rgba(255,255,255,0.86)", textShadow: "0 2px 8px rgba(0,0,0,0.9)" }}>{s.en}</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------- C: "Side Buffer" callout (reference: red script + leader lines) ----------------
export const SideBufferCallout: React.FC = () => {
  const f = useCurrentFrame() + T.bEnd; // absolute
  const lf = f - T.bEnd;
  const cam = camAt(f);
  // buffer heads meet at the middle of the gap (x≈0)
  const near = project([0, 1.105 + 0.12, 0.978], cam);
  const far = project([0, 1.105 + 0.12, -0.978], cam);
  const appear = smooth(lf / 14);
  const out = smooth((T.cEnd - f) / 10);
  const tx = 540, ty = 400;
  const draw = smooth((lf - 6) / 16);
  const line = (p: { x: number; y: number }, i: number) => {
    const L = Math.hypot(p.x - tx, p.y - (ty + 70));
    return (
      <g key={i}>
        <line x1={tx} y1={ty + 70} x2={p.x} y2={p.y} stroke="#fff" strokeWidth={4} strokeDasharray={L} strokeDashoffset={L * (1 - draw)} style={{ filter: "drop-shadow(0 0 4px rgba(0,0,0,0.8))" }} />
        <circle cx={p.x} cy={p.y} r={10 * draw} fill="none" stroke="#fff" strokeWidth={4} />
        <circle cx={p.x} cy={p.y} r={4 * draw} fill={RED} />
      </g>
    );
  };
  return (
    <AbsoluteFill style={{ opacity: out }}>
      <svg width={W} height={H} style={{ position: "absolute" }}>
        {[near, far].map(line)}
        <line x1={tx - 300 * appear} y1={ty + 70} x2={tx + 300 * appear} y2={ty + 70} stroke="#fff" strokeWidth={4} />
      </svg>
      <div style={{ position: "absolute", left: 0, width: W, top: ty - 70, textAlign: "center", transform: `scale(${0.85 + 0.15 * appear})`, opacity: appear }}>
        <div style={{ fontFamily: FR, fontStyle: "italic", fontWeight: 700, fontSize: 112, color: RED, WebkitTextStroke: "3px #fff", textShadow: "0 6px 20px rgba(0,0,0,0.6)", lineHeight: 1 }}>Side Buffer</div>
        <div style={{ fontFamily: HI, fontWeight: 800, fontSize: 52, color: "#fff", marginTop: 14, textShadow: "0 3px 12px rgba(0,0,0,0.9)" }}>साइड बफर</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------- G: cutaway labels ----------------
const LABELS: { key: keyof ReturnType<typeof cutAnchors>; en: string[]; hi: string; x: number; y: number; at: number }[] = [
  { key: "rod", en: ["PISTON", "ROD"], hi: "पिस्टन रॉड", x: 190, y: 560, at: 26 },
  { key: "spring", en: ["COMPRESSION", "SPRING"], hi: "कम्प्रेशन स्प्रिंग", x: 640, y: 545, at: 36 },
  { key: "cylinder", en: ["CYLINDER", "(BUFFER BODY)"], hi: "सिलेंडर (बफर बॉडी)", x: 640, y: 1200, at: 46 },
  { key: "bracket", en: ["MOUNTING", "BRACKET"], hi: "माउंटिंग ब्रैकेट", x: 250, y: 1290, at: 56 },
];

export const CutawayOverlay: React.FC = () => {
  const lf = useCurrentFrame();
  const cam = cutCamAt(lf);
  const an = cutAnchors(lf);
  const title = smooth((lf - 14) / 16);
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", top: 150, width: W, textAlign: "center", opacity: title, transform: `translateY(${(1 - title) * -20}px)` }}>
        <div style={{ fontFamily: OS, fontWeight: 600, fontSize: 84, letterSpacing: 10, color: "#1d1d1f" }}>SIDE BUFFER</div>
        <div style={{ fontFamily: HI, fontWeight: 700, fontSize: 44, color: RED, marginTop: -4 }}>साइड बफर — अंदर से</div>
        <div style={{ width: 120 * title, height: 5, background: RED, margin: "14px auto 0" }} />
      </div>
      <svg width={W} height={H} style={{ position: "absolute" }}>
        {LABELS.map((l) => {
          const p = project(an[l.key], cam);
          const d = smooth((lf - l.at) / 14);
          const above = l.y < p.y;
          const sx = l.x, sy = above ? l.y + 70 : l.y - 28;
          const L = Math.hypot(p.x - sx, p.y - sy);
          return (
            <g key={l.key} opacity={d}>
              <line x1={sx} y1={sy} x2={p.x} y2={p.y} stroke="#1d1d1f" strokeWidth={3} strokeDasharray={L} strokeDashoffset={L * (1 - d)} />
              <circle cx={p.x} cy={p.y} r={7} fill={RED} stroke="#fff" strokeWidth={2.5} />
            </g>
          );
        })}
      </svg>
      {LABELS.map((l) => {
        const d = smooth((lf - l.at) / 12);
        return (
          <div key={l.key} style={{ position: "absolute", left: l.x - 220, width: 440, top: l.y - 40, textAlign: "center", opacity: d }}>
            {l.y > 1000 && <div style={{ fontFamily: HI, fontWeight: 700, fontSize: 30, color: RED, marginBottom: 2 }}>{l.hi}</div>}
            {l.en.map((t) => (
              <div key={t} style={{ fontFamily: OS, fontWeight: 600, fontSize: 38, lineHeight: 1.12, color: "#1d1d1f", letterSpacing: 1.5 }}>
                {t}
              </div>
            ))}
            {l.y < 1000 && <div style={{ fontFamily: HI, fontWeight: 700, fontSize: 30, color: RED, marginTop: 2 }}>{l.hi}</div>}
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// ---------------- persistent chrome ----------------
export const TopTag: React.FC = () => {
  const f = useCurrentFrame();
  const o = smooth((f - 10) / 12);
  const dark = f >= T.fEnd && f < T.gEnd;
  return (
    <div style={{ position: "absolute", top: 70, left: 60, display: "flex", alignItems: "center", gap: 16, opacity: o }}>
      <div style={{ width: 10, height: 58, background: RED }} />
      <div>
        <div style={{ fontFamily: OS, fontWeight: 600, fontSize: 30, letterSpacing: 4, color: dark ? "#1d1d1f" : "#fff", textShadow: dark ? "none" : "0 2px 10px rgba(0,0,0,0.7)" }}>RAIL TECH EXPLAINED</div>
        <div style={{ fontFamily: HI, fontWeight: 700, fontSize: 26, color: dark ? RED : "#ffd9d6", textShadow: dark ? "none" : "0 2px 10px rgba(0,0,0,0.7)", marginTop: -2 }}>भारतीय रेल • साइड बफर</div>
      </div>
    </div>
  );
};

export const Disclaimer: React.FC = () => {
  const f = useCurrentFrame();
  const o = Math.max(Math.min(smooth((f - 8) / 10), smooth((150 - f) / 12)), smooth((f - (T.total - 75)) / 12));
  return (
    <div style={{ position: "absolute", bottom: 60, width: W, textAlign: "center", opacity: o * 0.85, fontFamily: IN, fontSize: 22, letterSpacing: 0.5, color: f >= T.fEnd && f < T.gEnd ? "#4a4a4c" : "#fff", textShadow: f >= T.fEnd && f < T.gEnd ? "none" : "0 1px 6px rgba(0,0,0,0.8)" }}>
      Independent fan-made educational animation · Not an official Indian Railways production
    </div>
  );
};

/** depth-of-field feel for macro shots: blurred edges, sharp centre */
export const MacroDOF: React.FC<{ amount: number }> = ({ amount }) => {
  if (amount < 0.02) return null;
  return (
    <AbsoluteFill
      style={{
        backdropFilter: `blur(${(7 * amount).toFixed(2)}px)`,
        WebkitMaskImage: "radial-gradient(ellipse 62% 40% at 50% 50%, transparent 45%, black 100%)",
        maskImage: "radial-gradient(ellipse 62% 40% at 50% 50%, transparent 45%, black 100%)",
      }}
    />
  );
};

export const Grade: React.FC<{ light?: boolean }> = ({ light }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: light ? "radial-gradient(ellipse at 50% 48%, rgba(0,0,0,0) 55%, rgba(40,30,20,0.25) 100%)" : "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 45%, rgba(10,6,4,0.55) 100%)" }} />
      {!light && <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(10,14,20,0.35) 0%, rgba(0,0,0,0) 18%, rgba(0,0,0,0) 70%, rgba(0,0,0,0.5) 100%)" }} />}
      <AbsoluteFill style={{ mixBlendMode: "overlay", opacity: 0.16 }}>
        <svg width={W} height={H}>
          <filter id="g">
            <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={f % 12} />
            <feColorMatrix type="saturate" values="0" />
          </filter>
          <rect width="100%" height="100%" filter="url(#g)" />
        </svg>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export { CUT_LEN };
