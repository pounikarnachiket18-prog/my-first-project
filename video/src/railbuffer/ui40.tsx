// 2D layer of the 40 s cut: one type system (Oswald display / Mukta Hindi /
// Inter small print), brand bug, animated callouts, transitions, grade.
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { H, W, camAt, project, smooth } from "./timeline";
import { HI, IN, OS } from "./fonts";
import { BRAIN_PATHS, BRAND_RED } from "./brand";
import { S40, D40, exLocal, railA } from "./cut40";
import { EX_AT, exAnchors, exCam, exState, heroComp } from "./exploded";

const RED = "#e0261c";
const INK = "#f4efe6";
const clampO = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const shadow = "0 2px 14px rgba(0,0,0,0.55)";

/** absolute frame inside a Sequence started at `from` */
const useAbs = (from: number) => useCurrentFrame() + from;
const fadeInOut = (f: number, a: number, b: number, inLen = 10, outLen = 10) => Math.min(smooth((f - a) / inLen), smooth((b - f) / outLen));

// ---------------- brand ----------------
export const BrainIcon: React.FC<{ size: number; stroke?: string; width?: number }> = ({ size, stroke = "#fff", width = 7 }) => (
  <svg width={size} height={size} viewBox="0 0 100 100" style={{ display: "block", overflow: "visible" }}>
    {BRAIN_PATHS.map((d, i) => (
      <path key={i} d={d} fill="none" stroke={stroke} strokeWidth={width} strokeLinecap="round" strokeLinejoin="round" />
    ))}
  </svg>
);

/** persistent channel bug, top-left */
export const BrandBug: React.FC = () => {
  const f = useCurrentFrame();
  const o = smooth((f - 6) / 14) * (1 - smooth((f - (S40.outro + 2)) / 8));
  if (o <= 0) return null;
  return (
    <div style={{ position: "absolute", top: 64, left: 56, display: "flex", alignItems: "center", gap: 14, opacity: o * 0.95 }}>
      <div style={{ width: 58, height: 58, borderRadius: 10, background: BRAND_RED, display: "flex", alignItems: "center", justifyContent: "center", boxShadow: "0 4px 16px rgba(0,0,0,0.35)" }}>
        <BrainIcon size={40} width={7.5} />
      </div>
      <div>
        <div style={{ fontFamily: OS, fontWeight: 600, fontSize: 30, letterSpacing: 3.5, color: "#fff", lineHeight: 1.05, textShadow: shadow }}>
          JUST KNOW <span style={{ color: "#ff3b30" }}>IT</span>
        </div>
        <div style={{ fontFamily: IN, fontWeight: 600, fontSize: 17, letterSpacing: 3, color: "rgba(255,255,255,0.82)", textShadow: shadow, marginTop: 3 }}>RAIL TECH · SIDE BUFFER</div>
      </div>
    </div>
  );
};

export const Disclaimer40: React.FC = () => {
  const f = useCurrentFrame();
  const o = Math.max(fadeInOut(f, 8, 140, 10, 12), smooth((f - (S40.outro + 60)) / 14));
  if (o <= 0) return null;
  return (
    <div style={{ position: "absolute", bottom: 54, width: W, textAlign: "center", opacity: o * 0.72, fontFamily: IN, fontSize: 21, letterSpacing: 0.4, color: "#fff", textShadow: "0 1px 6px rgba(0,0,0,0.8)" }}>
      Independent fan-made educational animation · Not an official Indian Railways production
    </div>
  );
};

// ---------------- reusable type blocks ----------------
/** soft top scrim so titles sit on a calm, dark field */
const Scrim: React.FC<{ o: number; h?: number; bottom?: boolean }> = ({ o, h = 760, bottom }) => (
  <div
    style={{
      position: "absolute",
      left: 0,
      width: W,
      height: h,
      [bottom ? "bottom" : "top"]: 0,
      opacity: o,
      background: `linear-gradient(${bottom ? "0deg" : "180deg"}, rgba(6,6,8,0.62) 0%, rgba(6,6,8,0.32) 55%, rgba(6,6,8,0) 100%)`,
    }}
  />
);

const Title: React.FC<{ en: string; hi: string; o: number; top: number; kicker?: string; size?: number }> = ({ en, hi, o, top, kicker, size = 92 }) => (
  <div style={{ position: "absolute", top, width: W, textAlign: "center", opacity: o, translate: `0 ${(1 - o) * 18}px` }}>
    {kicker && (
      <div style={{ fontFamily: OS, fontWeight: 500, fontSize: 28, letterSpacing: 9, color: "#ff5a4e", marginBottom: 10, textShadow: shadow }}>{kicker}</div>
    )}
    <div style={{ fontFamily: OS, fontWeight: 600, fontSize: size, letterSpacing: 8 + 6 * (1 - o), color: INK, lineHeight: 1.02, textShadow: shadow, whiteSpace: "nowrap" }}>{en}</div>
    <div style={{ width: 150 * o, height: 5, background: RED, margin: "16px auto 14px", borderRadius: 3 }} />
    <div style={{ fontFamily: HI, fontWeight: 800, fontSize: size * 0.56, color: "#fff", textShadow: shadow }}>{hi}</div>
  </div>
);

/** leader line + target dot (+ pulsing ring) drawn from a label to a projected point */
const Leader: React.FC<{ from: { x: number; y: number }; to: { x: number; y: number }; d: number; color?: string; elbow?: boolean }> = ({ from, to, d, color = "#fff", elbow = true }) => {
  const mid = elbow ? { x: to.x + (from.x - to.x) * 0.35, y: from.y } : from;
  const pts = elbow ? [from, mid, to] : [from, to];
  const L = pts.slice(1).reduce((a, p, i) => a + Math.hypot(p.x - pts[i].x, p.y - pts[i].y), 0);
  const path = pts.map((p, i) => `${i ? "L" : "M"}${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join(" ");
  const ring = smooth((d - 0.7) / 0.3);
  return (
    <g opacity={Math.min(1, d * 3)}>
      <path d={path} fill="none" stroke="rgba(0,0,0,0.35)" strokeWidth={6} strokeDasharray={L} strokeDashoffset={L * (1 - d)} />
      <path d={path} fill="none" stroke={color} strokeWidth={3} strokeDasharray={L} strokeDashoffset={L * (1 - d)} />
      <circle cx={to.x} cy={to.y} r={16 * ring} fill="none" stroke={color} strokeOpacity={0.5 * ring} strokeWidth={2} />
      <circle cx={to.x} cy={to.y} r={7 * ring} fill={RED} stroke="#fff" strokeWidth={2.5} />
    </g>
  );
};

// ---------------- BUFFER: "Side Buffer" callout (master scene C) ----------------
export const SideBufferCallout40: React.FC = () => {
  const o = useAbs(S40.callout);
  const cam = camAt(railA(o));
  const near = project([0, 1.105 + 0.15, 0.978], cam);
  const far = project([0, 1.105 + 0.15, -0.978], cam);
  const a = fadeInOut(o, S40.callout + 2, S40.question + 2, 12, 8);
  const d = smooth((o - (S40.callout + 8)) / 16);
  const anchor = { x: W / 2, y: 520 };
  return (
    <AbsoluteFill>
      <Scrim o={a} h={720} />
      <Title en="SIDE BUFFER" hi="साइड बफर" o={a} top={250} kicker="MEET THE" />
      <svg width={W} height={H} style={{ position: "absolute", opacity: a }}>
        {/* start each leader on its target's side so the two never cross */}
        {[far, near]
          .sort((a, b) => a.x - b.x)
          .map((p, i) => (
            <Leader key={i} from={{ x: anchor.x + (i ? 46 : -46), y: anchor.y }} to={p} d={d} elbow={false} />
          ))}
      </svg>
    </AbsoluteFill>
  );
};

// ---------------- QUESTION ----------------
export const QuestionCard: React.FC = () => {
  const o = useAbs(S40.question);
  const a = fadeInOut(o, S40.question + 4, S40.crash + 2, 12, 8);
  return (
    <AbsoluteFill>
      <Scrim o={a} h={780} />
      <div style={{ position: "absolute", top: 300, width: W, textAlign: "center", opacity: a, translate: `0 ${(1 - a) * 18}px` }}>
        <div style={{ fontFamily: OS, fontWeight: 500, fontSize: 30, letterSpacing: 10, color: "#ff5a4e", textShadow: shadow }}>WHAT IF</div>
        <div style={{ fontFamily: HI, fontWeight: 800, fontSize: 104, color: "#fff", lineHeight: 1.15, textShadow: shadow }}>बफर न हों तो?</div>
        <div style={{ width: 150 * a, height: 5, background: RED, margin: "14px auto 18px", borderRadius: 3 }} />
        <div style={{ fontFamily: OS, fontWeight: 500, fontSize: 40, letterSpacing: 5, color: INK, textShadow: shadow }}>THERE WERE NO BUFFERS?</div>
      </div>
    </AbsoluteFill>
  );
};

/** small status chip (e.g. SLOW MOTION) */
export const Chip: React.FC<{ from: number; to: number; text: string; dot?: boolean; top?: number }> = ({ from, to, text, dot = true, top = 210 }) => {
  const o = useAbs(from);
  const a = fadeInOut(o, from + 2, to, 8, 6);
  const blink = dot ? 0.55 + 0.45 * Math.cos(o * 0.35) : 0;
  return (
    <div style={{ position: "absolute", top, width: W, display: "flex", justifyContent: "center", opacity: a }}>
      <div style={{ display: "flex", alignItems: "center", gap: 14, padding: "10px 26px", borderRadius: 40, background: "rgba(10,10,12,0.55)", border: "1.5px solid rgba(255,255,255,0.28)" }}>
        {dot && <div style={{ width: 14, height: 14, borderRadius: 7, background: RED, opacity: blink }} />}
        <span style={{ fontFamily: OS, fontWeight: 500, fontSize: 30, letterSpacing: 7, color: "#fff" }}>{text}</span>
      </div>
    </div>
  );
};

/** freeze-frame verdict (story world is grayscaled underneath) */
export const FreezeCard: React.FC = () => {
  const o = useAbs(S40.freeze);
  const a = fadeInOut(o, S40.freeze + 1, S40.rewind + 2, 5, 4);
  const brk = smooth((o - S40.freeze) / 6);
  return (
    <AbsoluteFill>
      <Scrim o={a} h={760} />
      {/* viewfinder corners: we've stopped time */}
      <svg width={W} height={H} style={{ position: "absolute", opacity: a * 0.85 }}>
        {[[70, 290, 1, 1], [W - 70, 290, -1, 1], [70, H - 330, 1, -1], [W - 70, H - 330, -1, -1]].map(([x, y, sx, sy], i) => (
          <path key={i} d={`M${x} ${y + sy * 70 * brk} L${x} ${y} L${x + sx * 70 * brk} ${y}`} fill="none" stroke="#fff" strokeWidth={4} />
        ))}
      </svg>
      <div style={{ position: "absolute", top: 330, width: W, textAlign: "center", opacity: a, scale: `${1.06 - 0.06 * a}` }}>
        <div style={{ display: "inline-block", background: RED, color: "#fff", fontFamily: OS, fontWeight: 600, fontSize: 50, letterSpacing: 7, padding: "10px 34px 12px" }}>WITHOUT BUFFERS</div>
        <div style={{ fontFamily: HI, fontWeight: 800, fontSize: 62, color: "#fff", marginTop: 22, textShadow: shadow }}>डिब्बे एक-दूसरे पर चढ़ जाते हैं</div>
        <div style={{ fontFamily: OS, fontWeight: 500, fontSize: 30, letterSpacing: 5, color: INK, marginTop: 8, textShadow: shadow }}>COACHES RIDE OVER EACH OTHER</div>
      </div>
    </AbsoluteFill>
  );
};

export const Rewind40: React.FC = () => {
  const o = useAbs(S40.rewind);
  const lf = o - S40.rewind;
  const a = Math.min(smooth(lf / 3), smooth((S40.push - o) / 4));
  return (
    <AbsoluteFill style={{ opacity: a }}>
      <AbsoluteFill style={{ background: "repeating-linear-gradient(180deg, rgba(255,255,255,0.06) 0px, rgba(255,255,255,0.06) 2px, transparent 2px, transparent 6px)" }} />
      <div style={{ position: "absolute", top: 260 + ((lf * 61) % 1300), width: W, height: 22, background: "rgba(255,255,255,0.16)", filter: "blur(4px)" }} />
      <div style={{ position: "absolute", top: 210, width: W, display: "flex", justifyContent: "center" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 14, padding: "10px 26px", borderRadius: 40, background: "rgba(10,10,12,0.55)" }}>
          <span style={{ fontFamily: OS, fontWeight: 600, fontSize: 34, color: "#fff" }}>◀◀</span>
          <span style={{ fontFamily: OS, fontWeight: 500, fontSize: 30, letterSpacing: 7, color: "#fff" }}>REWIND</span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------- EXPLODE overlay ----------------
const EX_LABELS: { key: "rod" | "spring" | "cylinder" | "bracket"; n: string; en: string; hi: string; side: 1 | -1; dy: number }[] = [
  { key: "rod", n: "01", en: "PISTON ROD", hi: "पिस्टन रॉड", side: 1, dy: -10 },
  { key: "spring", n: "02", en: "COMPRESSION SPRING", hi: "कम्प्रेशन स्प्रिंग", side: -1, dy: -40 },
  { key: "cylinder", n: "03", en: "CYLINDER\n(BUFFER BODY)", hi: "सिलेंडर (बफर बॉडी)", side: 1, dy: 40 },
  { key: "bracket", n: "04", en: "MOUNTING BRACKET", hi: "माउंटिंग ब्रैकेट", side: -1, dy: 30 },
];

export const ExplodeOverlay: React.FC = () => {
  const o = useAbs(S40.explode);
  const L = exLocal(o);
  const cam = exCam(L);
  const an = exAnchors(L);
  const st = exState(L);
  const title = fadeInOut(L, EX_AT.title, 150, 14, 12);
  const labelsOut = 1 - smooth((L - EX_AT.labelsOut) / 12);
  const demo = fadeInOut(L, EX_AT.demo, 240, 12, 10);
  // force arrow above the head while the next buffer presses
  const head = project(an.head, cam);
  const press = st.comp / 0.115;
  return (
    <AbsoluteFill>
      <Title en="INSIDE THE BUFFER" hi="बफर के अंदर क्या है?" o={title} top={200} size={78} />
      <svg width={W} height={H} style={{ position: "absolute" }}>
        {EX_LABELS.map((l) => {
          const d = smooth((L - EX_AT[l.key]) / 14) * labelsOut;
          if (d <= 0) return null;
          const p = project(an[l.key], cam);
          const lx = l.side === 1 ? W - 64 - 300 : 64 + 300;
          return <Leader key={l.key} from={{ x: lx, y: p.y + l.dy }} to={p} d={d} />;
        })}
      </svg>
      {EX_LABELS.map((l) => {
        const d = smooth((L - EX_AT[l.key]) / 12) * labelsOut;
        if (d <= 0) return null;
        const p = project(an[l.key], cam);
        const left = l.side === 1 ? W - 64 - 300 : 64;
        return (
          <div key={l.key} style={{ position: "absolute", left, top: p.y + l.dy - 62, width: 300, textAlign: l.side === 1 ? "left" : "right", opacity: d, translate: `${(1 - d) * 24 * l.side}px 0` }}>
            <div style={{ fontFamily: OS, fontWeight: 600, fontSize: 24, letterSpacing: 4, color: "#ff5a4e" }}>{l.n}</div>
            <div style={{ fontFamily: OS, fontWeight: 600, fontSize: 34, letterSpacing: 1.5, lineHeight: 1.05, color: "#fff", borderBottom: "2px solid rgba(255,255,255,0.9)", paddingBottom: 6, whiteSpace: "pre-line" }}>{l.en}</div>
            <div style={{ fontFamily: HI, fontWeight: 700, fontSize: 28, color: "#ffb3aa", marginTop: 4 }}>{l.hi}</div>
          </div>
        );
      })}
      {/* function demo */}
      {demo > 0 && (
        <>
          <svg width={W} height={H} style={{ position: "absolute", opacity: demo }}>
            {/* incoming push (down, red) and rebound (up, white) */}
            <g opacity={press} transform={`translate(${head.x + 250} ${head.y - 120})`}>
              <path d="M0 -70 L0 40" stroke={RED} strokeWidth={10} strokeLinecap="round" />
              <path d="M-24 18 L0 52 L24 18" fill="none" stroke={RED} strokeWidth={10} strokeLinecap="round" strokeLinejoin="round" />
            </g>
          </svg>
          <Scrim o={demo} h={620} bottom />
          <div style={{ position: "absolute", top: 1450, width: W, textAlign: "center", opacity: demo, translate: `0 ${(1 - demo) * 16}px` }}>
            <div style={{ fontFamily: OS, fontWeight: 600, fontSize: 54, letterSpacing: 5, color: INK, whiteSpace: "nowrap" }}>
              THE SPRING <span style={{ color: "#ff6a3d" }}>ABSORBS</span> THE JOLT
            </div>
            <div style={{ fontFamily: HI, fontWeight: 800, fontSize: 46, color: "#fff", marginTop: 8 }}>स्प्रिंग झटका सोख लेती है</div>
          </div>
        </>
      )}
    </AbsoluteFill>
  );
};

// ---------------- COMPARE (split screen) ----------------
export const SplitLabels40: React.FC = () => {
  const o = useAbs(S40.compare);
  const a = smooth((o - (S40.compare + 8)) / 10) * (1 - smooth((o - (S40.outro - 2)) / 8));
  const chip = (top: number, ok: boolean) => (
    <div style={{ position: "absolute", top, left: 56, display: "flex", alignItems: "center", gap: 16, opacity: a, translate: `${(1 - a) * -30}px 0` }}>
      <div style={{ display: "flex", alignItems: "center", gap: 12, background: ok ? "rgba(18,120,64,0.94)" : "rgba(208,24,20,0.94)", padding: "9px 24px 11px", borderRadius: 6 }}>
        <span style={{ fontFamily: OS, fontWeight: 600, fontSize: 38, color: "#fff" }}>{ok ? "✓" : "✕"}</span>
        <span style={{ fontFamily: OS, fontWeight: 600, fontSize: 38, letterSpacing: 4, color: "#fff" }}>{ok ? "WITH BUFFERS" : "WITHOUT BUFFERS"}</span>
      </div>
      <span style={{ fontFamily: HI, fontWeight: 800, fontSize: 36, color: "#fff", textShadow: shadow }}>{ok ? "बफर के साथ" : "बिना बफर"}</span>
    </div>
  );
  return (
    <AbsoluteFill>
      {chip(190, false)}
      {chip(H / 2 + 36, true)}
    </AbsoluteFill>
  );
};

/** split reveal: the frame opens from a red line at the middle */
export const splitClip = (o: number) => {
  const t = smooth((o - S40.compare) / 10);
  return `inset(${(H / 2) * (1 - t)}px 0 ${(H / 2) * (1 - t)}px 0)`;
};
export const SplitDivider: React.FC = () => {
  const o = useAbs(S40.compare);
  const t = smooth((o - S40.compare) / 10);
  const fade = 1 - smooth((o - (S40.outro - 2)) / 8);
  return (
    <AbsoluteFill style={{ opacity: fade }}>
      <div style={{ position: "absolute", top: H / 2 - 4, left: 0, width: W, height: 8, background: "#0c0c0e", opacity: t }} />
      <div style={{ position: "absolute", top: H / 2 - 2, left: W / 2 - (W / 2) * smooth((o - S40.compare + 6) / 10), width: W * smooth((o - S40.compare + 6) / 10), height: 4, background: RED, boxShadow: `0 0 18px ${RED}` }} />
    </AbsoluteFill>
  );
};

// ---------------- OUTRO end card ----------------
export const EndCard40: React.FC = () => {
  const o = useAbs(S40.outro);
  const L = o - S40.outro;
  const name = smooth((L - 16) / 14);
  const sweep = interpolate(L, [22, 52], [-0.4, 1.4], clampO);
  const tag = smooth((L - 34) / 12);
  const cta = smooth((L - 48) / 12);
  const hit = Math.exp(-Math.max(0, L - 22) / 6) * (L >= 22 ? 1 : 0) * (heroComp(L) > 0 ? 1 : 0.6);
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", top: 1020, width: W, textAlign: "center" }}>
        <div style={{ display: "flex", justifyContent: "center", opacity: name, marginBottom: 22, scale: `${0.9 + 0.1 * name}` }}>
          <div style={{ width: 96, height: 96, borderRadius: 18, background: BRAND_RED, display: "flex", alignItems: "center", justifyContent: "center", boxShadow: `0 0 ${40 + 60 * hit}px rgba(192,1,15,${0.45 + 0.4 * hit})` }}>
            <BrainIcon size={66} width={7} />
          </div>
        </div>
        <div
          style={{
            fontFamily: OS,
            fontWeight: 600,
            fontSize: 128,
            letterSpacing: 10 + 14 * (1 - name),
            whiteSpace: "nowrap",
            lineHeight: 1,
            opacity: name,
            backgroundImage: `linear-gradient(100deg, #f6f1ea 0%, #f6f1ea ${sweep * 100 - 12}%, #ffffff ${sweep * 100 - 3}%, #fff6e0 ${sweep * 100}%, #f6f1ea ${sweep * 100 + 10}%, #f6f1ea 100%)`,
            WebkitBackgroundClip: "text",
            color: "transparent",
            filter: `drop-shadow(0 6px 24px rgba(0,0,0,0.6))`,
          }}
        >
          JUST KNOW <span style={{ WebkitTextFillColor: "#ff2a1e", color: "#ff2a1e" }}>IT</span>
        </div>
        <div style={{ width: 240 * tag, height: 5, background: BRAND_RED, margin: "26px auto 24px", borderRadius: 3, boxShadow: `0 0 18px ${BRAND_RED}` }} />
        <div style={{ fontFamily: IN, fontWeight: 400, fontSize: 42, color: "rgba(255,255,255,0.9)", opacity: tag, letterSpacing: 1 }}>Curiosity starts here.</div>
        <div style={{ marginTop: 54, opacity: cta, translate: `0 ${(1 - cta) * 16}px` }}>
          <span style={{ display: "inline-block", border: `2.5px solid ${BRAND_RED}`, background: "rgba(192,1,15,0.18)", color: "#fff", fontFamily: OS, fontWeight: 600, fontSize: 38, letterSpacing: 7, padding: "12px 38px", borderRadius: 6 }}>FOLLOW FOR MORE</span>
          <div style={{ fontFamily: HI, fontWeight: 700, fontSize: 36, color: "rgba(255,255,255,0.86)", marginTop: 18 }}>ऐसी और जानकारी के लिए फॉलो करें</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------- transitions + finishing ----------------
/** opacity of a layer that cross-dissolves in over [a, a+len] */
export const dissolveIn = (o: number, a: number, len: number) => smooth((o - a) / len);

export const DipToBlack: React.FC<{ at: number; len: number }> = ({ at, len }) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [at - len / 2, at, at + len / 2], [0, 1, 0], clampO);
  if (o <= 0) return null;
  return <AbsoluteFill style={{ background: "#050506", opacity: o }} />;
};

/** filmic finish: split-tone, vignette, gentle grain */
export const Grade40: React.FC<{ studio?: boolean }> = ({ studio }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {!studio && <AbsoluteFill style={{ mixBlendMode: "soft-light", background: "linear-gradient(180deg, rgba(255,196,130,0.28) 0%, rgba(255,196,130,0.06) 45%, rgba(20,70,90,0.22) 100%)" }} />}
      <AbsoluteFill style={{ background: studio ? "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 40%, rgba(0,0,0,0.6) 100%)" : "radial-gradient(ellipse at 50% 46%, rgba(0,0,0,0) 48%, rgba(8,6,4,0.5) 100%)" }} />
      <AbsoluteFill style={{ mixBlendMode: "overlay", opacity: 0.12 }}>
        <svg width={W} height={H}>
          <filter id="g40">
            <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={f % 16} />
            <feColorMatrix type="saturate" values="0" />
          </filter>
          <rect width="100%" height="100%" filter="url(#g40)" />
        </svg>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export { D40 };
