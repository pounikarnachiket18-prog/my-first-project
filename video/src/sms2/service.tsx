/** 0:41–0:47 — S (Service) built around the user's sewing-machine clip. */
import React from "react";
import { AbsoluteFill, OffthreadVideo, spring, staticFile, useCurrentFrame } from "remotion";
import { COL, WORD } from "../sms/theme";
import { ChapterTitle2, IconKind, NotifCard } from "./cards";
import C from "./cues.json";
import { Letter3D, Obj, Stage, clamp01, easeOut, kf, prog } from "./three";

const BAND = { top: 360, h: 460 };
const S_POS = { x: 270, y: BAND.top + BAND.h / 2 }; // on the fabric, left of the needle
const CARDS: { id: string; body: string; icon: IconKind; top: number }[] = [
  { id: "JD-QUIKDL-S", body: "Your order #4521 is out for delivery. Arriving today by 7 PM.", icon: "parcel", top: 850 },
  { id: "VM-CLINIC-S", body: "Reminder: your appointment is tomorrow at 10:30 AM.", icon: "calendar", top: 1037 },
  { id: "AX-HELPDK-S", body: "Your complaint #88210 has been resolved. Thank you.", icon: "check", top: 1224 },
];
// hand-drawn S for the stitch line (viewBox 0 0 100 140)
const S_PATH = "M80 30 C74 10 30 6 24 30 C18 54 80 62 79 96 C78 130 24 134 18 108";

const Sewing: React.FC<{ style?: React.CSSProperties }> = ({ style }) => (
  <OffthreadVideo src={staticFile("clips/sewing.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "cover", ...style }} />
);

export const SScene3: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + 1230;
  const enter = 1 - prog(f, 0, 20, easeOut); // arrives from below = continues P's tilt-down
  const whip = prog(g, C.S.exit, 1410);
  const push = 1 + 0.07 * (f / 180);
  const stitch = prog(g, C.S.arrive, C.S.stop, (x) => x);
  const pop = spring({ frame: g - C.S.stop, fps: 30, config: { damping: 11, stiffness: 170 } });
  const shine = prog(g, C.S.scan, C.S.scan + 16);
  const lineP = prog(g, C.S.line, C.S.line + 82);
  // head of the stitch, for the needle spark
  const k = 2.3;
  const sx0 = S_POS.x - 50 * k;
  const sy0 = S_POS.y - 70 * k;
  return (
    <AbsoluteFill style={{ background: "#0B0712", transform: `translateX(${-whip * 260}px)` }}>
      <AbsoluteFill style={{ transform: `translateY(${enter * 900}px)`, filter: whip > 0 ? `blur(${whip * 16}px)` : undefined }}>
        {/* blurred backdrop from the same clip */}
        <AbsoluteFill style={{ transform: "scale(1.25)" }}>
          <Sewing style={{ filter: "blur(34px) brightness(0.38) saturate(1.3)" }} />
        </AbsoluteFill>
        <AbsoluteFill style={{ background: `radial-gradient(ellipse 80% 50% at 50% 40%, ${COL.S}33, transparent 70%)`, mixBlendMode: "screen" }} />
        {/* crisp cinema window */}
        <div
          style={{
            position: "absolute",
            left: 0,
            top: BAND.top,
            width: 1080,
            height: BAND.h,
            overflow: "hidden",
            WebkitMaskImage: "linear-gradient(180deg, transparent 0%, black 9%, black 91%, transparent 100%)",
            maskImage: "linear-gradient(180deg, transparent 0%, black 9%, black 91%, transparent 100%)",
          }}
        >
          <div style={{ position: "absolute", left: 0, top: -40, width: 1080, height: 608, transform: `scale(${push})`, transformOrigin: "65% 45%" }}>
            <Sewing style={{ filter: "contrast(1.06) saturate(1.05)" }} />
          </div>
          <AbsoluteFill style={{ background: `linear-gradient(90deg, ${COL.S}30, transparent 45%)`, mixBlendMode: "soft-light" }} />
        </div>
        {/* stitched S on the fabric */}
        <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0, opacity: 1 - 0.55 * pop }}>
          <defs>
            <mask id="stitchReveal">
              <path d={S_PATH} transform={`translate(${sx0} ${sy0}) scale(${k})`} stroke="white" strokeWidth={14} fill="none" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - stitch} strokeLinecap="round" />
            </mask>
          </defs>
          <g mask="url(#stitchReveal)">
            <path d={S_PATH} transform={`translate(${sx0} ${sy0}) scale(${k})`} stroke="rgba(0,0,0,.45)" strokeWidth={4.2} fill="none" strokeDasharray="3.2 2.4" strokeLinecap="round" />
            <path d={S_PATH} transform={`translate(${sx0 - 1.5} ${sy0 - 1.5}) scale(${k})`} stroke="#EBDDFF" strokeWidth={3} fill="none" strokeDasharray="3.2 2.4" strokeLinecap="round" style={{ filter: `drop-shadow(0 0 6px ${COL.S})` }} />
          </g>
        </svg>
        {stitch > 0 && stitch < 1 && <NeedleSpark t={stitch} x0={sx0} y0={sy0} k={k} />}
        <Stage cam={{ ry: kf(f, [[0, -22], [180, 12]]) }}>
          <Obj x={S_POS.x - 540} y={S_POS.y - 960} z={40} s={0.6 + 0.4 * pop}>
            {g >= C.S.stop && <Letter3D ch="S" size={300} color={COL.S} finish="acrylic" glow={0.45 + 0.45 * shine * (1 - shine) * 4} depth={60} />}
          </Obj>
        </Stage>
        {g >= C.S.scan && shine < 1 && (
          <div style={{ position: "absolute", left: S_POS.x - 170 + 340 * shine - 40, top: S_POS.y - 180, width: 80, height: 360, background: "linear-gradient(90deg, transparent, rgba(255,255,255,.45), transparent)", transform: "skewX(-16deg)", mixBlendMode: "screen" }} />
        )}
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,.55) 0%, rgba(0,0,0,0) 18%)" }} />
      <div style={{ position: "absolute", top: 110, width: "100%", opacity: 1 - whip }}>
        <ChapterTitle2 t={g - C.S.stop - 4} num="03" word={WORD.S} color={COL.S} />
      </div>
      {/* service timeline */}
      <div style={{ position: "absolute", left: 92, top: 900, width: 4, height: 470 * lineP, background: `linear-gradient(180deg, ${COL.S}, ${COL.S}55)`, boxShadow: `0 0 12px ${COL.S}`, opacity: 1 - whip }} />
      {CARDS.map((c, i) => {
        const t = g - C.S.cards[i];
        return (
          <React.Fragment key={c.id}>
            <div style={{ position: "absolute", left: 81, top: c.top + 84, width: 26, height: 26, borderRadius: 13, background: COL.S, boxShadow: `0 0 18px ${COL.S}`, transform: `scale(${clamp01(t / 6)})`, opacity: 1 - whip }} />
            <div style={{ position: "absolute", left: 132, top: c.top, opacity: 1 - whip }}>
              <NotifCard sender={c.id} body={c.body} t={t} width={910} icon={c.icon} iconBg="linear-gradient(160deg,#C9A2FF,#7B3FE4)" tilt={0} from="front" />
            </div>
          </React.Fragment>
        );
      })}
      <AbsoluteFill style={{ background: `linear-gradient(90deg, transparent, ${COL.T}55)`, opacity: whip, mixBlendMode: "screen" }} />
    </AbsoluteFill>
  );
};

/** Bright point travelling along the stitch path (sampled numerically). */
const NeedleSpark: React.FC<{ t: number; x0: number; y0: number; k: number }> = ({ t, x0, y0, k }) => {
  const segs: [number, number][][] = [
    [[80, 30], [74, 10], [30, 6], [24, 30]],
    [[24, 30], [18, 54], [80, 62], [79, 96]],
    [[79, 96], [78, 130], [24, 134], [18, 108]],
  ];
  const u = t * 3;
  const si = Math.min(2, Math.floor(u));
  const s = u - si;
  const [p0, p1, p2, p3] = segs[si];
  const b = (a: number, b1: number, c: number, d: number) => (1 - s) ** 3 * a + 3 * (1 - s) ** 2 * s * b1 + 3 * (1 - s) * s * s * c + s ** 3 * d;
  const x = x0 + k * b(p0[0], p1[0], p2[0], p3[0]);
  const y = y0 + k * b(p0[1], p1[1], p2[1], p3[1]);
  return <div style={{ position: "absolute", left: x - 14, top: y - 14, width: 28, height: 28, borderRadius: 14, background: "radial-gradient(circle, white 0%, #E3CCFF 30%, transparent 70%)", boxShadow: `0 0 24px ${COL.S}` }} />;
};
