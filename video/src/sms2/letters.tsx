/** 0:15–0:27 — suffix letters lift out of the inbox, then the keycap anatomy. */
import React from "react";
import { AbsoluteFill, Freeze, spring, useCurrentFrame } from "remotion";
import { COL, Cat, DISPLAY, MONO } from "../sms/theme";
import { Label } from "./cards";
import C from "./cues.json";
import { BANK, InboxScene2, inboxSuffixScreen } from "./opening";
import { Box3D, Cam, Dust, Floor, Letter3D, Obj, Stage, easeOut, kf, prog, project } from "./three";

const CATS: Cat[] = ["G", "P", "S", "T"];
const FLOOR_Y = 200;
const SIZE = 230;

const Reflection: React.FC<{ ch: string; size: number; color: string; a?: number }> = ({ ch, size, color, a = 0.22 }) => (
  <div
    style={{
      position: "absolute",
      left: 0,
      top: 0,
      transform: "translate(-50%, 0) scaleY(-1)",
      transformOrigin: "50% 0",
      fontFamily: DISPLAY,
      fontWeight: 900,
      fontSize: size,
      lineHeight: 1,
      color,
      opacity: a,
      WebkitMaskImage: "linear-gradient(0deg, black 0%, transparent 55%)",
      maskImage: "linear-gradient(0deg, black 0%, transparent 55%)",
      filter: "blur(2px)",
    }}
  >
    {ch}
  </div>
);

export const GlossFloor: React.FC<{ y: number; tint: string; grid?: boolean }> = ({ y, tint, grid = true }) => (
  <Floor
    y={y}
    bg={`radial-gradient(ellipse 40% 40% at 50% 50%, ${tint}33 0%, rgba(6,8,14,0.9) 55%, rgba(3,4,8,0.98) 80%)${
      grid ? ", repeating-linear-gradient(90deg, rgba(255,255,255,0.045) 0 2px, transparent 2px 160px), repeating-linear-gradient(0deg, rgba(255,255,255,0.045) 0 2px, transparent 2px 160px)" : ""
    }`}
  />
);

/* ---------------- LETTERS + QUESTION (450–630) ---------------- */
const lettersCam = (f: number): Cam => ({
  ry: kf(f, [
    [0, 0],
    [70, -14],
    [140, 12],
    [180, 6],
  ]),
  rx: kf(f, [
    [0, 0],
    [40, -11],
  ]),
  y: kf(f, [
    [0, 0],
    [40, -40],
  ]),
  dolly: kf(f, [
    [0, 0],
    [60, -80],
    [180, 90],
  ]),
});
export const LettersScene: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + C.letters.lift;
  const back = prog(f, 0, 26);
  const starts = inboxSuffixScreen(C.letters.lift - 1);
  const lands = C.letters.land.map((x) => x - C.letters.lift);
  const glitchOn = C.letters.glitch.some((c) => g >= c && g < c + 3);
  const cam: Cam = { ...lettersCam(f), x: glitchOn ? (Math.sin(g * 7) > 0 ? 26 : -26) : 0 };
  const q = prog(g, C.letters.q, C.letters.q + 34);
  return (
    <AbsoluteFill style={{ background: "#04060B" }}>
      {/* the inbox falls back into darkness */}
      <AbsoluteFill style={{ transform: `scale(${1 - 0.3 * back})`, filter: `blur(${back * 16}px) brightness(${1 - 0.8 * back})`, opacity: 1 - prog(f, 18, 40) }}>
        <Freeze frame={C.letters.lift - 1 - C.inbox.start}>
          <InboxScene2 />
        </Freeze>
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: prog(f, 6, 30), background: "radial-gradient(ellipse 70% 45% at 50% 52%, #141B2E 0%, transparent 70%)" }} />
      <AbsoluteFill style={{ filter: glitchOn ? "drop-shadow(9px 0 0 rgba(255,0,70,.75)) drop-shadow(-9px 0 0 rgba(0,220,255,.75))" : undefined }}>
        <Stage cam={cam}>
          <GlossFloor y={FLOOR_Y} tint="#4C6BFF" />
          {/* big "?" drawn behind the letters */}
          <Obj y={-420} z={-700}>
            <svg width={900} height={1300} viewBox="0 0 100 150" style={{ position: "absolute", left: -450, top: -650, overflow: "visible" }}>
              <path d="M28 46 C28 16 74 12 76 42 C78 64 50 66 50 92 L50 104" fill="none" stroke="white" strokeWidth={7} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - q} opacity={0.16} />
              <circle cx={50} cy={128} r={5 * prog(g, C.letters.q + 30, C.letters.q + 38)} fill="white" opacity={0.16} />
            </svg>
          </Obj>
          {CATS.map((c, i) => {
            const s0 = starts.find((st) => st.cat === c)!;
            const startAt = Math.max(0, lands[i] - 18);
            const p = prog(f, startAt, lands[i]);
            const fx = (i - 1.5) * 250;
            const fy = FLOOR_Y - SIZE * 0.5;
            const sx = s0.x - 540;
            const sy = s0.y - 960;
            const s0k = (40 * 0.9 * s0.k * 1.25) / SIZE;
            const bounce = f >= lands[i] ? -26 * Math.sin(prog(f, lands[i], lands[i] + 10) * Math.PI) * (1 - prog(f, lands[i], lands[i] + 10)) : 0;
            const tilt = C.letters.tilt[i] ? 28 * Math.sin(prog(g, C.letters.tilt[i], C.letters.tilt[i] + 14) * Math.PI) : 0;
            const x = sx + (fx - sx) * p;
            const sinkAway = c === "T" ? 0 : prog(f, 166 + i * 2, 180) * 520;
            const y = sy + (fy - sy) * p - 260 * Math.sin(p * Math.PI) + bounce + sinkAway;
            const z = 260 * Math.sin(p * Math.PI);
            const s = s0k + (1 - s0k) * p;
            const landed = f >= lands[i];
            const ring = landed ? prog(f, lands[i], lands[i] + 16) : 0;
            return (
              <React.Fragment key={c}>
                {landed && (
                  <Obj x={fx} y={FLOOR_Y - 1} rx={90}>
                    <div style={{ position: "absolute", left: -140, top: -60, width: 280, height: 120, borderRadius: "50%", background: "radial-gradient(ellipse, rgba(0,0,0,.75), transparent 70%)" }} />
                    <div style={{ position: "absolute", left: -150, top: -150, width: 300, height: 300, borderRadius: "50%", border: `4px solid ${COL[c]}`, transform: `scale(${0.3 + 1.3 * ring})`, opacity: 1 - ring }} />
                  </Obj>
                )}
                {landed && f < 166 && (
                  <Obj x={fx} y={FLOOR_Y}>
                    <Reflection ch={c} size={SIZE} color={COL[c]} />
                  </Obj>
                )}
                <Obj x={x} y={y} z={z} s={s} ry={(1 - p) * 360 + tilt}>
                  <Letter3D ch={c} size={SIZE} color={COL[c]} finish="metal" glow={landed ? 0.7 : 0.4} depth={52} />
                </Obj>
              </React.Fragment>
            );
          })}
          <Dust f={f} n={26} color="#BFD3FF" spread={[1600, 1400, 1400]} seed="lt" />
        </Stage>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* ---------------- ANATOMY: keycaps (630–810) ---------------- */
const CAP_W = 74;
const CAP_H = 100;
const CAP_D = 56;
const PITCH = 84;
const PLATE_TOP = 72;
const capX = (i: number) => (i - 5) * PITCH;

export const AnatomyScene2: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + C.anatomy.tFly;
  const tLand = C.anatomy.tLand - C.anatomy.tFly;
  const dive = C.anatomy.dive - C.anatomy.tFly;
  const capY = PLATE_TOP - CAP_H / 2;
  const rise = prog(g, C.anatomy.rise, C.anatomy.rise + 12, easeOut);
  const cap10Y = capY - 74 * rise;
  const cam: Cam = {
    ry: kf(f, [
      [0, 0],
      [70, -11],
      [dive, 7],
    ]),
    rx: kf(f, [
      [0, 0],
      [40, -12],
      [dive, -8],
      [180, 0],
    ]),
    x: kf(f, [
      [0, 0],
      [70, 70],
      [dive, 90],
      [180, capX(10)],
    ]),
    y: kf(f, [
      [dive, 0],
      [180, cap10Y],
    ]),
    dolly: kf(f, [
      [0, 0],
      [dive, 140],
      [180, 1330],
    ]),
  };
  // which character the category key shows
  const flaps = C.anatomy.flaps;
  const seq = ["T", "G", "P", "S", "T", "G"];
  let ci = 0;
  let flipA = 0;
  flaps.forEach((c, k) => {
    const q = prog(g, c, c + 8, (x) => x);
    if (q > 0) {
      flipA = q < 1 ? -90 * Math.sin(q * Math.PI) : flipA;
      if (q >= 0.5) ci = k + 1;
    }
  });
  const catCh = seq[ci] as Cat;
  const catCol = COL[catCh];
  const sink = prog(g, C.anatomy.sink, C.anatomy.sink + 12);
  const comp = prog(g, C.anatomy.company, C.anatomy.company + 14);
  const lab = prog(g, C.anatomy.label, C.anatomy.label + 14);
  // screen-space brackets follow the camera
  const pL = project([capX(3) - CAP_W / 2, PLATE_TOP + 40, CAP_D / 2], cam);
  const pR = project([capX(8) + CAP_W / 2, PLATE_TOP + 40, CAP_D / 2], cam);
  const pT = project([capX(10), cap10Y - CAP_H / 2 - 30, CAP_D / 2], cam);
  // flying T from the previous scene
  const fly = prog(f, 0, tLand);
  const T3 = f < tLand;
  const tp = project([1.5 * 250, FLOOR_Y - SIZE * 0.5, 0], lettersCam(180));
  const tStart = { x: tp.x - 540, y: tp.y - 960, z: 0, k: tp.k };
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 50% at 50% 50%, #111829 0%, #04060B 70%)" }}>
      <AbsoluteFill style={{ top: 560, height: 120, opacity: 1 - prog(f, dive, dive + 6) }}>
        <Label text="SENDER ID" t={f - 4} color="#9FB6E0" size={30} />
      </AbsoluteFill>
      <Stage cam={cam}>
        <GlossFloor y={PLATE_TOP + 36} tint="#3D5BFF" grid={false} />
        <Obj y={PLATE_TOP + 18}>
          <Box3D w={1010} h={36} d={190} faces={{ front: "linear-gradient(180deg,#2A3142,#151A25)", side: "#121620", top: "linear-gradient(180deg,#1E2432,#272E3F)" }} />
        </Obj>
        {/* light pool under the category key */}
        <Obj x={capX(10)} y={PLATE_TOP - 1} rx={90}>
          <div style={{ position: "absolute", left: -160, top: -100, width: 320, height: 200, borderRadius: "50%", background: `radial-gradient(ellipse, ${catCol}88, transparent 70%)`, opacity: rise }} />
        </Obj>
        {BANK.split("").map((ch, i) => {
          const isCat = i === 10;
          const at = isCat ? tLand : 6 + i * 3;
          if (f < at) return null;
          const pop = spring({ frame: f - at, fps: 30, config: { damping: 11, stiffness: 220 } });
          const sunk = i <= 1 ? sink * 34 : 0;
          const y = (isCat ? cap10Y : capY + sunk) - (1 - pop) * 60;
          const dim = i <= 1 ? 1 - 0.65 * sink : i === 2 || i === 9 ? 0.8 : 1;
          const c = isCat ? catCol : "#E9EDF5";
          const glowIt = isCat ? 0.5 + 0.5 * rise : 0;
          return (
            <Obj key={i} x={capX(i)} y={y} rx={isCat ? flipA : 0} s={0.6 + 0.4 * pop}>
              <Box3D
                w={CAP_W}
                h={CAP_H}
                d={CAP_D}
                radius={12}
                faces={{
                  front: isCat ? `linear-gradient(170deg, ${catCol}55, #141926 70%)` : "linear-gradient(170deg,#2C3446,#151A26)",
                  side: isCat ? `${catCol}55` : "#10141D",
                  top: isCat ? `${catCol}88` : "#3A4358",
                }}
                frontStyle={{ display: "flex", alignItems: "center", justifyContent: "center", boxShadow: isCat ? `0 0 ${30 + 50 * glowIt}px ${catCol}` : "inset 0 2px 0 rgba(255,255,255,.12)" }}
                front={
                  <span style={{ fontFamily: MONO, fontWeight: 800, fontSize: 64, color: c, opacity: dim, textShadow: isCat ? `0 0 20px ${catCol}` : undefined }}>{isCat ? catCh : ch}</span>
                }
              />
            </Obj>
          );
        })}
        {T3 && (
          <Obj x={tStart.x + (capX(10) - tStart.x) * fly} y={tStart.y + (capY - tStart.y) * fly - 180 * Math.sin(fly * Math.PI)} z={tStart.z + 200 * Math.sin(fly * Math.PI)} s={tStart.k + (0.38 - tStart.k) * fly} ry={-200 * fly}>
            <Letter3D ch="T" size={SIZE} color={COL.T} finish="metal" glow={0.8} depth={52} />
          </Obj>
        )}
        <Dust f={f} n={20} color="#BFD3FF" spread={[1600, 1200, 1200]} seed="an" />
      </Stage>
      {/* brackets + labels in screen space */}
      <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0, opacity: 1 - prog(f, dive, dive + 5) }}>
        <path d={`M ${pL.x} ${pL.y} L ${pL.x} ${pL.y + 22} L ${pR.x} ${pR.y + 22} L ${pR.x} ${pR.y}`} fill="none" stroke="#7D8AA8" strokeWidth={4} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - comp} />
        <path d={`M ${pT.x - 60} ${pT.y} L ${pT.x - 60} ${pT.y - 22} L ${pT.x + 60} ${pT.y - 22} L ${pT.x + 60} ${pT.y}`} fill="none" stroke={catCol} strokeWidth={5} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - lab} style={{ filter: `drop-shadow(0 0 8px ${catCol})` }} />
      </svg>
      <div style={{ position: "absolute", left: (pL.x + pR.x) / 2 - 200, width: 400, top: pL.y + 44, textAlign: "center", fontFamily: MONO, fontSize: 30, letterSpacing: "0.3em", color: "#8792AE", opacity: comp * (1 - prog(f, dive, dive + 5)) }}>COMPANY</div>
      <div
        style={{
          position: "absolute",
          left: Math.min(pT.x - 200, 1080 - 420),
          width: 400,
          top: pT.y - 92,
          textAlign: "center",
          fontFamily: MONO,
          fontWeight: 700,
          fontSize: 40,
          letterSpacing: "0.28em",
          color: catCol,
          textShadow: `0 0 24px ${catCol}`,
          opacity: lab * (1 - prog(f, dive, dive + 5)),
          transform: `translateY(${(1 - lab) * 16}px)`,
        }}
      >
        CATEGORY
      </div>
      {/* through the key into the G chapter */}
      <AbsoluteFill style={{ background: COL.G, opacity: prog(f, 174, 180) * 0.9, mixBlendMode: "screen" }} />
    </AbsoluteFill>
  );
};

