// Motion graphics of the 56 s cut: cold-open hook (letterbox, lens reticle,
// kinetic question), chapter markers, smash-cut flash, "now you know" beat.
// Everything is a pure function of the frame; springs come from remotion.
import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame } from "remotion";
import { H, W, project, smooth } from "./timeline";
import { HI, IN, OS } from "./fonts";
import { BRAND_RED } from "./brand";
import { HOOK60, S60 } from "./cut60";

const RED = "#e0261c";
const INK = "#f4efe6";
const clampO = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const FPS = 30;
type V3 = [number, number, number];
type Cam = { pos: V3; tgt: V3; fov: number };
const sp = (f: number, damping = 16, mass = 0.7) => spring({ frame: f, fps: FPS, config: { damping, mass, stiffness: 140 } });

// ---------------- hook camera (macro on the hero buffer pair) ----------------
const io = (t: number) => {
  const x = Math.min(1, Math.max(0, t));
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
};
const mix3 = (a: V3, b: V3, t: number) => a.map((v, i) => v + (b[i] - v) * t) as V3;
/** buffer heads of coaches A and B meet here (near side) */
export const HOOK_TARGET: V3 = [0.0, 1.105, 0.978];
export const hookCam = (h: number): Cam => {
  // 0–118: slow macro push; 118–178: pull out to reveal the coach ends
  const push = io(h / 118);
  const pull = io((h - 118) / 60);
  const p1 = mix3([1.05, 1.5, 3.35], [0.62, 1.3, 2.6], push);
  const t1 = mix3([0.0, 1.08, 0.82], [0.0, 1.105, 0.94], push);
  const pos = mix3(p1, [1.7, 1.95, 5.3], pull);
  const tgt = mix3(t1, [0.0, 1.25, 0.6], pull);
  const fov = 34 - 4 * push + 16 * pull;
  // breathing handheld drift
  const b = 0.004;
  return {
    pos: [pos[0] + b * Math.sin(h / 23), pos[1] + b * Math.sin(h / 31 + 1), pos[2]] as V3,
    tgt,
    fov,
  };
};

// ---------------- hook overlay ----------------
/** cinematic bars that open at the smash cut */
export const Letterbox: React.FC<{ size?: number }> = ({ size = 190 }) => {
  const f = useCurrentFrame();
  const open = io((f - (HOOK60 - 2)) / 10);
  const inn = io(f / 14);
  const h = size * inn * (1 - open);
  if (h <= 0.5) return null;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div style={{ position: "absolute", top: 0, width: W, height: h, background: "#000" }} />
      <div style={{ position: "absolute", bottom: 0, width: W, height: h, background: "#000" }} />
    </AbsoluteFill>
  );
};

/** word that rises out of a mask, sharpening as it lands */
const MaskWord: React.FC<{ t: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ t, children, style }) => (
  <span style={{ display: "inline-block", overflow: "hidden", verticalAlign: "bottom", padding: "0 0.06em", ...style }}>
    <span style={{ display: "inline-block", translate: `0 ${(1 - t) * 105}%`, opacity: Math.min(1, t * 1.6), filter: `blur(${(1 - t) * 10}px)` }}>{children}</span>
  </span>
);

/** tracked-out kicker typed in letter by letter */
const Typed: React.FC<{ text: string; f: number; at: number; cps?: number; style: React.CSSProperties }> = ({ text, f, at, cps = 1.4, style }) => {
  const n = Math.max(0, Math.floor((f - at) * cps));
  return (
    <div style={style}>
      {text.split("").map((c, i) => (
        <span key={i} style={{ opacity: i < n ? 1 : 0 }}>
          {c}
        </span>
      ))}
    </div>
  );
};

/** lens reticle that locks onto the buffer pair */
const Reticle: React.FC<{ f: number; cam: Cam }> = ({ f, cam }) => {
  const p = project(HOOK_TARGET, cam);
  const lockT = sp(f - 30, 13, 0.8);
  const out = smooth((f - 116) / 12);
  const a = smooth((f - 24) / 8) * (1 - out);
  if (a <= 0) return null;
  const s = 420 - 150 * lockT; // bracket box size
  const arm = 46;
  const rot = (f - 24) * 0.6;
  const pulse = 0.5 + 0.5 * Math.sin(f / 5);
  const corner = (sx: number, sy: number) => (
    <path key={`${sx}${sy}`} d={`M ${sx * (s / 2)} ${sy * (s / 2 - arm)} L ${sx * (s / 2)} ${sy * (s / 2)} L ${sx * (s / 2 - arm)} ${sy * (s / 2)}`} stroke={INK} strokeWidth={3} fill="none" strokeLinecap="square" />
  );
  const hud = smooth((f - 52) / 8);
  const readout = Math.min(99.4, Math.max(0, (f - 52) * 3.1));
  return (
    <div style={{ position: "absolute", left: p.x, top: p.y, opacity: a }}>
      <svg width={600} height={600} viewBox="-300 -300 600 600" style={{ position: "absolute", left: -300, top: -300, overflow: "visible" }}>
        <circle r={s * 0.36} fill="none" stroke={RED} strokeWidth={2} strokeDasharray="4 10" transform={`rotate(${rot})`} opacity={0.9} />
        <circle r={s * 0.36 + 10 + 8 * pulse} fill="none" stroke={RED} strokeWidth={1.5} opacity={0.35 * lockT} />
        {[-1, 1].map((sx) => [-1, 1].map((sy) => corner(sx, sy)))}
        {[0, 90, 180, 270].map((r) => (
          <line key={r} x1={0} y1={-(s / 2 + 22)} x2={0} y2={-(s / 2 + 6)} stroke={INK} strokeWidth={2} transform={`rotate(${r})`} opacity={0.8} />
        ))}
        <circle r={4} fill={RED} opacity={lockT} />
      </svg>
      <div style={{ position: "absolute", left: s / 2 + 26, top: -s / 2 + 4, opacity: hud, translate: `${(1 - hud) * 14}px 0`, fontFamily: IN, fontWeight: 600, fontSize: 25, letterSpacing: 3, color: INK, lineHeight: 1.6, whiteSpace: "nowrap", textShadow: "0 1px 8px rgba(0,0,0,0.8)" }}>
        <div style={{ color: "#ff5a4e" }}>● OBJECT 01</div>
        <div>FUNCTION: <span style={{ color: f > 90 ? "#ff5a4e" : INK }}>{f > 90 ? "?" : "SCANNING"}</span></div>
        <div style={{ opacity: 0.75 }}>MATCH {readout.toFixed(1)}%</div>
      </div>
    </div>
  );
};

export const HookOverlay: React.FC = () => {
  const f = useCurrentFrame();
  const cam = hookCam(f);
  const exit = smooth((f - 160) / 16);
  const kick = smooth((f - 10) / 10);
  const w = (at: number) => sp(f - at, 15, 0.6);
  const thisHit = sp(f - 82, 9, 0.6);
  const under = smooth((f - 96) / 12);
  const hiQ = smooth((f - 104) / 12);
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {/* readability: soft dark gradients top and bottom */}
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0) 30%, rgba(0,0,0,0) 62%, rgba(0,0,0,0.7) 100%)" }} />
      <Reticle f={f} cam={cam} />
      <AbsoluteFill style={{ opacity: 1 - exit, scale: `${1 + 0.12 * exit}`, filter: `blur(${10 * exit}px)` }}>
        {/* kicker */}
        <div style={{ position: "absolute", top: 268, width: W, textAlign: "center", opacity: kick }}>
          <Typed
            text="HAVE YOU EVER WONDERED"
            f={f}
            at={12}
            style={{ fontFamily: IN, fontWeight: 600, fontSize: 34, letterSpacing: 9 + 6 * (1 - kick), color: INK, textShadow: "0 2px 12px rgba(0,0,0,0.7)" }}
          />
          <div style={{ width: 90 * smooth((f - 26) / 12), height: 3, background: RED, margin: "20px auto 18px" }} />
          <div style={{ fontFamily: HI, fontWeight: 700, fontSize: 46, color: INK, opacity: smooth((f - 34) / 12), translate: `0 ${(1 - smooth((f - 34) / 12)) * 12}px`, textShadow: "0 2px 12px rgba(0,0,0,0.7)" }}>
            क्या आपने कभी सोचा है…
          </div>
        </div>
        {/* the question */}
        <div style={{ position: "absolute", top: 1270, width: W, textAlign: "center", fontFamily: OS, fontWeight: 600, color: INK, lineHeight: 1.0, textShadow: "0 4px 24px rgba(0,0,0,0.65)" }}>
          <div style={{ fontSize: 104, letterSpacing: 4 }}>
            <MaskWord t={w(64)}>WHY</MaskWord> <MaskWord t={w(70)}>IS</MaskWord>{" "}
            <span style={{ display: "inline-block", position: "relative", scale: `${0.6 + 0.4 * thisHit}`, opacity: Math.min(1, thisHit * 2), color: "#ff3b2e" }}>
              THIS
              <span style={{ position: "absolute", left: "6%", bottom: -6, height: 6, width: `${88 * under}%`, background: RED, boxShadow: `0 0 18px ${RED}` }} />
            </span>
          </div>
          <div style={{ fontSize: 104, letterSpacing: 4, marginTop: 14 }}>
            <MaskWord t={w(88)}>ON</MaskWord> <MaskWord t={w(92)}>EVERY</MaskWord> <MaskWord t={w(96)}>TRAIN?</MaskWord>
          </div>
          <div style={{ fontFamily: HI, fontWeight: 800, fontSize: 58, marginTop: 30, opacity: hiQ, translate: `0 ${(1 - hiQ) * 14}px` }}>ट्रेन में ये क्यों लगा होता है?</div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** warm light-burst that covers a cut at frame `at` (absolute) */
export const FlashCut: React.FC<{ at: number; len?: number; peak?: number }> = ({ at, len = 10, peak = 0.85 }) => {
  const f = useCurrentFrame();
  const a = interpolate(f, [at - len * 0.35, at, at + len * 0.65], [0, peak, 0], clampO);
  if (a <= 0) return null;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, #fff7ea 0%, #ffd9a8 40%, rgba(255,150,90,0.7) 100%)", opacity: a, mixBlendMode: "screen" }} />
    </AbsoluteFill>
  );
};

// ---------------- chapter markers ----------------
export const CHAPTERS = [
  { at: S60.buffer + 14, n: "01", en: "THE PART", hi: "पुर्ज़ा" },
  { at: S60.question + 2, n: "02", en: "WHAT IF", hi: "अगर न हों तो" },
  { at: S60.explode + 24, n: "03", en: "INSIDE", hi: "अंदर क्या है" },
  { at: S60.compare + 6, n: "04", en: "THE PROOF", hi: "फ़र्क देखिए" },
];
const CH_LEN = 84;

/** top-right chapter tag: red rule draws, number slides, label types on, wipes off */
export const ChapterMarker: React.FC<{ n: string; en: string; hi: string }> = ({ n, en, hi }) => {
  const L = useCurrentFrame();
  const rule = io(L / 12);
  const num = sp(L - 4, 14, 0.6);
  const lab = smooth((L - 10) / 10);
  const wipe = io((L - (CH_LEN - 14)) / 14);
  const shown = Math.floor(Math.max(0, L - 10) * 1.6);
  return (
    <div
      style={{
        position: "absolute",
        top: 62,
        right: 56,
        display: "flex",
        alignItems: "center",
        gap: 16,
        clipPath: `inset(0 0 0 ${wipe * 100}%)`,
        filter: "drop-shadow(0 2px 10px rgba(0,0,0,0.6))",
      }}
    >
      <div style={{ textAlign: "right", opacity: lab }}>
        <div style={{ fontFamily: IN, fontWeight: 600, fontSize: 20, letterSpacing: 5, color: INK }}>{en.slice(0, shown)}</div>
        <div style={{ fontFamily: HI, fontWeight: 700, fontSize: 24, color: "rgba(255,255,255,0.8)", marginTop: 2 }}>{hi}</div>
      </div>
      <div style={{ width: 3, height: 64 * rule, background: RED, boxShadow: `0 0 12px ${RED}` }} />
      <div style={{ fontFamily: OS, fontWeight: 600, fontSize: 56, color: INK, lineHeight: 1, overflow: "hidden", height: 62 }}>
        <div style={{ translate: `0 ${(1 - num) * 100}%` }}>{n}</div>
      </div>
    </div>
  );
};
export { CH_LEN };

// ---------------- takeaway ----------------
export const Takeaway: React.FC = () => {
  const L = useCurrentFrame();
  const w = (at: number) => sp(L - at, 15, 0.6);
  const rule = io((L - 26) / 14);
  const hi = smooth((L - 30) / 12);
  const sub = smooth((L - 46) / 14);
  const exit = smooth((L - 112) / 14);
  return (
    <AbsoluteFill style={{ pointerEvents: "none", opacity: 1 - exit, filter: `blur(${8 * exit}px)`, translate: `0 ${-30 * exit}px` }}>
      <div style={{ position: "absolute", top: 1010, width: W, textAlign: "center", color: INK, textShadow: "0 4px 24px rgba(0,0,0,0.6)" }}>
        <div style={{ fontFamily: OS, fontWeight: 600, fontSize: 132, letterSpacing: 6, lineHeight: 1 }}>
          <MaskWord t={w(8)}>NOW</MaskWord> <MaskWord t={w(13)}>YOU</MaskWord>{" "}
          <MaskWord t={w(18)} style={{ color: "#ff3b2e" }}>
            KNOW.
          </MaskWord>
        </div>
        <div style={{ width: 200 * rule, height: 4, background: BRAND_RED, margin: "28px auto 24px", boxShadow: `0 0 16px ${BRAND_RED}` }} />
        <div style={{ fontFamily: HI, fontWeight: 800, fontSize: 62, opacity: hi, translate: `0 ${(1 - hi) * 12}px` }}>अब आप जानते हैं।</div>
        <div style={{ marginTop: 40, opacity: sub, translate: `0 ${(1 - sub) * 14}px` }}>
          <div style={{ fontFamily: IN, fontWeight: 400, fontSize: 36, lineHeight: 1.45, color: "rgba(255,255,255,0.9)" }}>
            Two buffers at every coach end,
            <br />
            soaking up every push and jolt.
          </div>
          <div style={{ fontFamily: HI, fontWeight: 600, fontSize: 36, marginTop: 16, color: "rgba(255,255,255,0.82)" }}>हर धक्का, हर झटका — बफर सोख लेते हैं</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** fan-made note on the end card */
export const Disclaimer60: React.FC = () => {
  const L = useCurrentFrame();
  const o = smooth((L - 60) / 14);
  return (
    <div style={{ position: "absolute", bottom: 54, width: W, textAlign: "center", opacity: o * 0.72, fontFamily: IN, fontSize: 21, letterSpacing: 0.4, color: "#fff", textShadow: "0 1px 6px rgba(0,0,0,0.8)" }}>
      Independent fan-made educational animation · Not an official Indian Railways production
    </div>
  );
};

/** heavier vignette + cool shadows for the cold open */
export const HookGrade: React.FC = () => {
  const f = useCurrentFrame();
  const a = 1 - smooth((f - (HOOK60 - 4)) / 6);
  return (
    <AbsoluteFill style={{ pointerEvents: "none", opacity: a }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 70% 52% at 50% 50%, rgba(0,0,0,0) 30%, rgba(4,6,10,0.72) 100%)" }} />
      <AbsoluteFill style={{ mixBlendMode: "soft-light", background: "linear-gradient(180deg, rgba(40,70,110,0.35), rgba(255,170,110,0.25))" }} />
    </AbsoluteFill>
  );
};

export { H };
