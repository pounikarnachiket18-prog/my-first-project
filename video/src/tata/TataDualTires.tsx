/**
 * TATA dual-tyre reel: Blender plates (720×1280, upscaled) + labels in the "mindset mode" style
 * (heavy lowercase Poppins typed with a cursor, red boxes, ink pills, hand-drawn circles).
 * No captions: only the labels. Label positions follow 3D anchors exported by blender/shots.py.
 */
import React from "react";
import { AbsoluteFill, Audio, Easing, Img, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { K, Typed, ip } from "./Kinetic";
import { W, H, clamp01, loadFonts } from "./theme";
import { SEGS, T, TOTAL, shotAt, ShotId } from "./timeline";
import framesManifest from "./frames.json";
import A from "../../public/tata/anchors/A.json";
import B from "../../public/tata/anchors/B.json";
import C from "../../public/tata/anchors/C.json";
import D from "../../public/tata/anchors/D.json";
import E from "../../public/tata/anchors/E.json";
import F from "../../public/tata/anchors/F.json";
import G from "../../public/tata/anchors/G.json";

loadFonts();

const ANCH: Record<ShotId, Record<string, any>> = { A, B, C, D, E, F, G };
const FRAMES = framesManifest as Record<string, number[]>;
const GREEN = "#1FB866";
const WHITE = "#FFFFFF";

/** anchor of a shot at reel frame o (nearest exported frame) */
const anchor = (shot: ShotId, o: number, key: string) => {
  const seg = SEGS.find((s) => s.shot === shot)!;
  const fr = seg.refStart + (o - seg.outStart);
  const tbl = ANCH[shot];
  const keys = Object.keys(tbl).map(Number);
  const lo = Math.min(...keys);
  const hi = Math.max(...keys);
  return tbl[String(Math.max(lo, Math.min(hi, fr)))][key];
};
const px = (p: number[]) => [p[0] * W, p[1] * H];

const nearest = (list: number[], f: number) => {
  let best = list[0];
  for (const v of list) if (Math.abs(v - f) < Math.abs(best - f)) best = v;
  return best;
};

// ------------------------------------------------------------------ plate
const Plate: React.FC = () => {
  const f = useCurrentFrame();
  const { seg, frame } = shotAt(f);
  const list = FRAMES[seg.shot] ?? [];
  if (!list.length) return <AbsoluteFill style={{ background: "#222" }} />;
  const n = nearest(list, frame);
  return (
    <AbsoluteFill>
      <Img src={staticFile(`tata/renders/${seg.shot}/f${String(n).padStart(4, "0")}.jpg`)} style={{ width: W, height: H }} />
    </AbsoluteFill>
  );
};

/** white flash on the dual → wide-single swap (reference: flash/crossfade at 31.07 s) */
const Flash: React.FC<{ at: number }> = ({ at }) => {
  const f = useCurrentFrame();
  const v = f < at ? ip(f, [at - 5, at], [0, 0.9], Easing.in(Easing.quad)) : ip(f, [at, at + 8], [0.9, 0], Easing.out(Easing.quad));
  return <AbsoluteFill style={{ background: "#fff", opacity: v, pointerEvents: "none" }} />;
};

const Vignette: React.FC<{ strength?: number }> = ({ strength = 0.9 }) => (
  <AbsoluteFill style={{ background: `radial-gradient(ellipse 70% 52% at 50% 50%, rgba(0,0,0,0) 45%, rgba(0,0,0,${strength}) 100%)` }} />
);

/** soft dark wash at the top so white type reads on any plate */
const TopShade: React.FC = () => (
  <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(5,8,20,0.42) 0%, rgba(5,8,20,0.18) 26%, rgba(5,8,20,0) 40%)" }} />
);

// ------------------------------------------------------------------ label pieces
const Disclaimer: React.FC = () => (
  <div
    style={{
      position: "absolute",
      top: 96,
      left: 0,
      right: 0,
      textAlign: "center",
      fontFamily: K.font,
      fontWeight: 600,
      fontSize: 23,
      color: "rgba(255,255,255,0.88)",
      letterSpacing: 0.2,
      textShadow: "0 2px 8px rgba(0,0,0,0.6)",
    }}
  >
    illustrative even load distribution · tyre ratings and inflation matter
  </div>
);

type Run = { t: string; hl?: "box" | "red" | "circle" | "strike" | "green" | "greenbox" };

const Title: React.FC<{ lines: Run[][]; at: number; y?: number; size?: number }> = ({ lines, at, y = 236, size = 76 }) => (
  <Typed lines={lines} start={at} cps={26} size={size} color={WHITE} y={y} shadow cursorUntil={at + 75} lineGap={1.12} />
);

const Sub: React.FC<{ text: string; at: number; y?: number; size?: number }> = ({ text, at, y = 350, size = 34 }) => (
  <Typed lines={[[{ t: text }]]} start={at} cps={48} size={size} weight={700} color="rgba(255,255,255,0.95)" y={y} shadow cursorUntil={at + 30} />
);

/** box label that pops in with overshoot */
const Badge: React.FC<{
  text: string;
  at: number;
  x: number;
  y: number;
  size?: number;
  bg?: string;
  fg?: string;
  out?: number;
  radius?: number;
  border?: string;
}> = ({ text, at, x, y, size = 46, bg = K.red, fg = WHITE, out, radius = 10, border }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (f < at || (out !== undefined && f >= out + 8)) return null;
  const p = spring({ frame: f - at, fps, config: { damping: 11, stiffness: 190 } });
  const q = out !== undefined ? ip(f, [out, out + 8], [1, 0]) : 1;
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        transform: `translate(-50%, -50%) scale(${p * (0.6 + 0.4 * q)})`,
        opacity: q,
        background: bg,
        color: fg,
        fontFamily: K.font,
        fontWeight: 800,
        fontSize: size,
        lineHeight: 1,
        padding: `${size * 0.26}px ${size * 0.38}px ${size * 0.16}px`,
        borderRadius: radius,
        whiteSpace: "nowrap",
        letterSpacing: -size * 0.01,
        border,
        boxShadow: "0 8px 22px rgba(0,0,0,0.35)",
      }}
    >
      {text}
    </div>
  );
};

/** hand-drawn loop around an ellipse, drawn on like a marker stroke */
const HandCircle: React.FC<{ shot: ShotId; k: string; at: number; color: string; seed?: number; dur?: number }> = ({ shot, k, at, color, seed = 1, dur = 14 }) => {
  const f = useCurrentFrame();
  if (f < at) return null;
  const a = anchor(shot, f, k);
  const cx = a.cx * W;
  const cy = a.cy * H;
  const rx = a.rx * W * 1.1;
  const ry = a.ry * H * 1.1;
  const N = 72;
  const turns = 1.1;
  const pts: string[] = [];
  for (let i = 0; i <= N; i++) {
    const t = i / N;
    const th = -Math.PI * 0.62 + seed + 2 * Math.PI * turns * t;
    const wob = 1 + 0.025 * Math.sin(3 * th + seed * 2) + 0.05 * t;
    pts.push(`${(cx + rx * wob * Math.cos(th)).toFixed(1)},${(cy + ry * wob * Math.sin(th)).toFixed(1)}`);
  }
  const p = Easing.out(Easing.cubic)(clamp01((f - at) / dur));
  const d = `M${pts.join(" L")}`;
  return (
    <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
      <path d={d} fill="none" stroke="rgba(0,0,0,0.35)" strokeWidth={11} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} transform="translate(2,4)" />
      <path d={d} fill="none" stroke={color} strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
    </svg>
  );
};

/** label box + marker leader line to a point */
const Leader: React.FC<{ text: string; at: number; lx: number; ly: number; to: () => number[]; size?: number }> = ({ text, at, lx, ly, to, size = 36 }) => {
  const f = useCurrentFrame();
  if (f < at) return null;
  const [tx, ty] = to();
  const p = Easing.out(Easing.cubic)(clamp01((f - at - 4) / 12));
  const ex = lx + (tx - lx) * p;
  const ey = ly + (ty - ly) * p;
  return (
    <>
      <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
        <line x1={lx} y1={ly} x2={ex} y2={ey} stroke="rgba(0,0,0,0.35)" strokeWidth={8} strokeLinecap="round" transform="translate(2,3)" />
        <line x1={lx} y1={ly} x2={ex} y2={ey} stroke={WHITE} strokeWidth={6} strokeLinecap="round" />
        {p > 0.95 ? <circle cx={tx} cy={ty} r={11} fill={K.red} stroke={WHITE} strokeWidth={4} /> : null}
      </svg>
      <Badge text={text} at={at} x={lx} y={ly} size={size} bg={K.ink} border="3px solid #fff" />
    </>
  );
};

/** C: bracket along the rail over the tandem group */
const Bracket: React.FC<{ at: number; out: number }> = ({ at, out }) => {
  const f = useCurrentFrame();
  if (f < at || f >= out + 8) return null;
  const [lx, y] = px(anchor("C", f, "bracket_l"));
  const [rx] = px(anchor("C", f, "bracket_r"));
  const p = Easing.out(Easing.cubic)(clamp01((f - at) / 14));
  const q = ip(f, [out, out + 8], [1, 0]);
  const mid = (lx + rx) / 2;
  const half = ((rx - lx) / 2) * p;
  const yy = y - 26;
  return (
    <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, opacity: q, overflow: "visible" }}>
      {[{ c: "rgba(0,0,0,0.35)", w: 11, t: "translate(2,4)" }, { c: K.red, w: 8, t: "" }].map((s, i) => (
        <path
          key={i}
          d={`M${mid - half},${yy + 26 * p} L${mid - half},${yy} L${mid + half},${yy} L${mid + half},${yy + 26 * p}`}
          fill="none"
          stroke={s.c}
          strokeWidth={s.w}
          strokeLinecap="round"
          strokeLinejoin="round"
          transform={s.t}
        />
      ))}
    </svg>
  );
};

/** C: down arrow from a badge to the rail above an axle */
const DownArrow: React.FC<{ at: number; x: number; y0: number; y1: number }> = ({ at, x, y0, y1 }) => {
  const f = useCurrentFrame();
  if (f < at) return null;
  const p = Easing.out(Easing.cubic)(clamp01((f - at - 3) / 10));
  const ye = y0 + (y1 - y0) * p;
  return (
    <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
      <line x1={x} y1={y0} x2={x} y2={ye - 14} stroke={K.red} strokeWidth={9} strokeLinecap="round" />
      <path d={`M${x - 20},${ye - 22} L${x},${ye} L${x + 20},${ye - 22} Z`} fill={K.red} stroke={K.red} strokeWidth={4} strokeLinejoin="round" />
    </svg>
  );
};

/** shows children for reel frames [from, from+durationInFrames); frames stay absolute (unlike <Sequence>) */
const Show: React.FC<{ from: number; durationInFrames: number; children: React.ReactNode }> = ({ from, durationInFrames, children }) => {
  const f = useCurrentFrame();
  return f >= from && f < from + durationInFrames ? <>{children}</> : null;
};

// ------------------------------------------------------------------ the reel
const BADGE_Y = 478;

export const TataDualTires: React.FC<{ vo?: string }> = ({ vo }) => {
  const f = useCurrentFrame();
  const flashAt = SEGS.find((s) => s.shot === "G")!.outStart;
  const shot = shotAt(f).seg.shot;
  const seg = (s: ShotId) => SEGS.find((x) => x.shot === s)!;
  const span = (s: ShotId, s2: ShotId = s) => ({ from: seg(s).outStart, durationInFrames: seg(s2).outEnd - seg(s).outStart });

  // C anchors (for badge x positions)
  const cRail = (k: string) => px(anchor("C", f, k));
  // D tyre anchors
  const dT = (k: string) => px(anchor("D", f, k));
  const eTarget = () => {
    const p = anchor("E", f, "patch_target");
    return [(1 - p[0]) * W, (1 - p[1]) * H]; // bottom-right patch (cutaway is symmetric about the frame centre)
  };

  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Plate />
      {shot === "E" ? <Vignette /> : null}
      {shot !== "E" ? <TopShade /> : null}
      <Disclaimer />

      {/* A — why two tyres */}
      <Show {...span("A")}>
        <Title lines={[[{ t: "why " }, { t: "two tyres", hl: "box" }, { t: "?" }]]} at={T(4)} />
        <HandCircle shot="A" k="c_front" at={T(50)} color={K.red} seed={0.4} />
        <HandCircle shot="A" k="c_rear" at={T(58)} color={K.red} seed={1.7} />
        <Badge text="two tyres side by side" at={T(64)} x={W / 2} y={BADGE_Y} />
      </Show>

      {/* B — each tyre has a load limit */}
      <Show {...span("B")}>
        <Title lines={[[{ t: "each tyre has a" }], [{ t: "load limit", hl: "box" }]]} at={T(113)} size={72} />
        <Sub text="set by its size, rating & inflation" at={T(150)} y={420} />
        <Leader text="outer tyre" at={T(160)} lx={230} ly={640} to={() => px(anchor("B", f, "outer_hub"))} />
        <Leader text="inner tyre" at={T(176)} lx={790} ly={600} to={() => { const p = anchor("B", f, "inner_tread"); return px([Math.min(p[0], 0.95), p[1]]); }} />
      </Show>

      {/* C — tandem axle group, 21 t, then split evenly */}
      <Show from={seg("C").outStart} durationInFrames={T(380) - seg("C").outStart}>
        <Title lines={[[{ t: "tandem axle group" }]]} at={T(219)} />
        <Sub text="india legal limit · MoRTH 2018" at={T(245)} />
      </Show>
      <Show {...span("C")}>
        <Bracket at={T(298)} out={T(380)} />
        <Badge text="21,000 kg" at={T(318)} x={W / 2} y={cRail("bracket_l")[1] - 98} size={58} out={T(380)} />
      </Show>
      <Show from={T(380)} durationInFrames={seg("C").outEnd - T(380)}>
        <Title lines={[[{ t: "split " }, { t: "evenly", hl: "box" }, { t: ": two axles" }]]} at={T(381)} />
        <Badge text="21,000 ÷ 2" at={T(398)} x={W / 2} y={392} size={40} bg={K.ink} radius={999} border="3px solid #fff" />
        <Badge text="10,500 kg" at={T(436)} x={cRail("axle_front_rail")[0]} y={BADGE_Y + 70} size={46} />
        <Badge text="10,500 kg" at={T(444)} x={cRail("axle_rear_rail")[0]} y={BADGE_Y + 70} size={46} />
        <DownArrow at={T(440)} x={cRail("axle_front_rail")[0]} y0={BADGE_Y + 108} y1={cRail("axle_front_rail")[1] - 6} />
        <DownArrow at={T(448)} x={cRail("axle_rear_rail")[0]} y0={BADGE_Y + 108} y1={cRail("axle_rear_rail")[1] - 6} />
      </Show>

      {/* D — four tyres per axle */}
      <Show {...span("D")}>
        <Title lines={[[{ t: "four tyres", hl: "box" }, { t: " per axle" }]]} at={T(514)} />
        <Sub text="even share assumed" at={T(540)} />
        <Badge text="10,500 ÷ 4 ≈ 2,625 kg each" at={T(565)} x={W / 2} y={BADGE_Y} size={42} />
        {(["-1_outer", "-1_inner", "1_inner", "1_outer"] as const).map((k, i) => {
          const [x, y] = dT(`tire_${k}`);
          return <Badge key={k} text="2,625" at={T(600 + i * 4)} x={x} y={y - 40} size={30} bg={K.ink} border="2px solid #fff" radius={8} />;
        })}
      </Show>

      {/* E — own contact patch (cutaway) */}
      <Show {...span("E")}>
        <Title lines={[[{ t: "each tyre: its own" }], [{ t: "contact patch", hl: "box" }]]} at={T(665)} size={70} y={226} />
        <Sub text="view from under the road · cutaway" at={T(712)} y={420} size={32} />
        <Badge text="8 tyres · 8 contact patches" at={T(730)} x={W / 2} y={H * 0.5} size={42} />
        <Leader text="contact patch" at={T(806)} lx={W / 2} ly={H * 0.8} to={eTarget} />
      </Show>

      {/* F + G — or one wide single tyre */}
      <Show {...span("F", "G")}>
        <Title lines={[[{ t: "or " }, { t: "one wide single", hl: "box" }, { t: " tyre" }]]} at={T(867)} size={66} />
      </Show>
      <Show {...span("F")}>
        <HandCircle shot="F" k="c_front" at={T(874)} color={K.red} seed={0.9} />
        <HandCircle shot="F" k="c_rear" at={T(880)} color={K.red} seed={2.2} />
        <Badge text="dual tyres" at={T(884)} x={W / 2} y={BADGE_Y} />
      </Show>
      <Show {...span("G")}>
        <HandCircle shot="G" k="c_front" at={T(938)} color={GREEN} seed={0.3} />
        <HandCircle shot="G" k="c_rear" at={T(943)} color={GREEN} seed={1.4} />
        <Badge text="wide single tyres" at={T(940)} x={W / 2} y={BADGE_Y} bg={GREEN} />
        <Sub text="same goal: support the load" at={T(957)} y={345} size={38} />
        <Sub text="illustrative alternative · load-rated wide single tyres" at={T(975)} y={548} size={23} />
      </Show>

      <Flash at={flashAt} />
      {vo ? <Audio src={staticFile(vo)} /> : null}
    </AbsoluteFill>
  );
};

export const TATA_TOTAL = TOTAL;
