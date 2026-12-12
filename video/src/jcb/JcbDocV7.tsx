// v7 = the 1:20 cut of v6: shots trimmed to the user's ElevenLabs lines (public/jcb7/edl.json),
// captions timed to the voice.  Overlays stay keyed to SOURCE film time, so they follow the cut.
// v6 = the v5 shot-for-shot film with the "mindset mode" motion-graphics layer on top, all text in Hinglish:
//  - lowercase heavy Poppins phrases typed on with a cursor, one key word per phrase in a red box / circle / strike
//  - a hand-drawn red circle + red tag that tracks each control on screen (from the Blender anchors)
//  - a 5-square grid that fills during "3–5 sec", pixel confetti when the engine starts
//  - a few short full cards (light / dark / red) at natural pauses, turtle / rabbit pixel chips
//  - the not-training card, then the follow end card clicked by a pixel cursor
// No persistent top follow bar (standing preference).
import React from "react";
import { AbsoluteFill, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { CardBg, Confetti, CountGrid, EndCardK, K, Pixel, Pop, Run, Typed, clamp01, usePoppins } from "./KineticJcb";
import { Watermark } from "./JcbDocV2";
import captions from "../../public/jcb7/captions_hi.json";
import edl from "../../public/jcb7/edl.json";
import anchorsJson from "../../public/jcb5/anchors.json";

const FPS = 30;
const LAST_SHOT = 3177;
const SRC_END = (LAST_SHOT + 1) / FPS;
type Seg = { src_a: number; src_b: number; out_a: number; out_b: number };
const EDL = (edl as { edl: Seg[] }).edl;
const OUT_FILM = Math.round((edl as { film: number }).film * FPS) / FPS; // cut length
const DISC = 3.5;
const END_CARD = 2.5;
export const V7_FRAMES = Math.round((OUT_FILM + DISC + END_CARD) * FPS); // 2400 = 1:20
const srcT = (t: number) => {
  const e = EDL.find((x) => t < x.out_b) ?? EDL[EDL.length - 1];
  return Math.min(e.src_a + Math.max(0, t - e.out_a), e.src_b - 0.5 / FPS);
};
const FILM = SRC_END; // overlay timeline is the source film
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const fr = (s: number) => Math.round(s * FPS);

type XY = [number, number];
const ANCH = anchorsJson as unknown as Record<string, Record<string, XY>>;
type Cap = { a: number; b: number; runs: Run[] };
const CAPS = captions as Cap[];

// ---------------------------------------------------------------- full cards (short, at pauses only)
type Card = { a: number; b: number; tone: "light" | "dark" | "red"; lines: Run[][]; pix?: "turtle" | "rabbit" | "excavator" | "joystick"; confetti?: boolean };
const CARDS: Card[] = [
  { a: 26.15, b: 27.9, tone: "light", pix: "joystick", lines: [[{ t: "ab ise " }, { t: "chalana", hl: "box" }], [{ t: "seekhte hain." }]] },
  { a: 42.0, b: 44.7, tone: "light", lines: [[{ t: "digging ke liye ready?" }], [{ t: "abhi nahi.", hl: "circle" }]] },
  { a: 91.05, b: 93.2, tone: "light", pix: "turtle", lines: [[{ t: "machine bahut" }], [{ t: "dheere", hl: "box" }, { t: " chal rahi?" }]] },
  { a: 103.9, b: SRC_END, tone: "dark", confetti: true, lines: [[{ t: "kya aapne" }], [{ t: "basics", hl: "circle" }, { t: " seekh liye?" }]] },
];
const inCard = (t: number) => CARDS.some((c) => t >= c.a && t < c.b);

const FullCard: React.FC<{ c: Card; t: number }> = ({ c, t }) => {
  const f = useCurrentFrame();
  if (t < c.a || t >= c.b) return null;
  const inP = clamp01((t - c.a) / 0.18);
  const outP = clamp01((c.b - t) / 0.15);
  const scale = 0.92 + 0.08 * inP;
  const ink = c.tone === "light" ? K.ink : "#fff";
  const textY = c.pix ? 560 : 400;
  return (
    <AbsoluteFill style={{ opacity: Math.min(inP * 1.6, outP), transform: `scale(${scale})` }}>
      <CardBg tone={c.tone} />
      {c.confetti ? <Confetti n={20} seed={5} /> : null}
      {c.pix ? (
        <Pop at={fr(c.a) + 2} ox={540} oy={340}>
          <Pixel name={c.pix} px={13} x={540} y={340} bob={6} />
        </Pop>
      ) : null}
      <Typed lines={c.lines} start={fr(c.a) + 2} cps={48} size={84} color={c.tone === "red" ? "#fff" : ink} y={textY} cursorUntil={fr(c.b)} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- typed Hinglish phrase captions
const Captions: React.FC<{ t: number; st: number }> = ({ t, st }) => {
  const c = CAPS.find((x) => t >= x.a && t < x.b);
  if (!c || inCard(st)) return null;
  const n = c.runs.reduce((s, r) => s + r.t.length, 0);
  const size = Math.min(60, Math.floor(960 / (0.6 * n)));
  const o = clamp01((c.b - t) / 0.08);
  return (
    <div style={{ opacity: o }}>
      <Typed lines={[c.runs]} start={fr(c.a)} cps={45} size={size} color="#fff" y={1080 - 200} shadow cursorUntil={fr(c.b) - 4} />
    </div>
  );
};

// ---------------------------------------------------------------- red circle + tag tracking a control
type Mark = { a: number; b: number; key: string; tag: string; w?: number; h?: number; dx?: number; dy?: number };
const MARKS: Mark[] = [
  { a: 3.55, b: 5.25, key: "lock", tag: "safety lock lever" },
  { a: 5.4, b: 8.3, key: "ljoy", tag: "left lever" },
  { a: 8.5, b: 12.9, key: "pedal", tag: "travel controls", w: 300, h: 170 },
  { a: 13.45, b: 15.8, key: "footL", tag: "sirf footrest", w: 220, h: 130 },
  { a: 13.6, b: 15.8, key: "footR", tag: "", w: 220, h: 130 },
  { a: 18.45, b: 19.8, key: "rjoy", tag: "right lever" },
  { a: 19.95, b: 21.25, key: "throttle", tag: "throttle dial" },
  { a: 21.4, b: 22.4, key: "start", tag: "start button", w: 160, h: 110 },
  { a: 22.55, b: 23.35, key: "boom", tag: "boom", w: 260, h: 150 },
  { a: 23.45, b: 24.6, key: "arm", tag: "arm", w: 260, h: 150 },
  { a: 24.65, b: 25.9, key: "bucket", tag: "bucket", w: 280, h: 190 },
  { a: 30.6, b: 35.3, key: "start", tag: "", w: 200, h: 130 },
  { a: 39.2, b: 41.8, key: "throttle", tag: "clockwise ↻", w: 220, h: 150 },
  { a: 45.2, b: 48.5, key: "lock", tag: "90° ghumaiye" },
  { a: 52.1, b: 54.6, key: "ljoy", tag: "left lever" },
  { a: 81.1, b: 83.0, key: "rjoy", tag: "right lever" },
  { a: 94.1, b: 97.8, key: "display", tag: "yahan tap karo", w: 280, h: 200, dx: -0.21, dy: -0.03 },
];

// hand-drawn loop in pixel space (dash animation stays correct, stroke stays even)
const HandEllipse: React.FC<{ h: number; w: number; h2: number }> = ({ h, w, h2 }) => {
  const X = (v: number) => (v / 100) * w;
  const Y = (v: number) => (v / 50) * h2;
  const d = `M${X(58)},${Y(6)} C${X(88)},${Y(4)} ${X(99)},${Y(16)} ${X(97)},${Y(27)} C${X(95)},${Y(40)} ${X(72)},${Y(47)} ${X(48)},${Y(46)} C${X(22)},${Y(45)} ${X(3)},${Y(37)} ${X(3)},${Y(25)} C${X(3)},${Y(12)} ${X(24)},${Y(4)} ${X(50)},${Y(5)} C${X(60)},${Y(5)} ${X(70)},${Y(7)} ${X(76)},${Y(10)}`;
  const e = 1 - Math.pow(1 - clamp01(h), 3);
  return (
    <svg width={w} height={h2} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
      <path d={d} fill="none" stroke={K.red} strokeWidth={7} strokeLinecap="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - e} />
    </svg>
  );
};

const TrackMark: React.FC<{ m: Mark; frame: number; size: number }> = ({ m, frame, size }) => {
  const t = frame / FPS;
  if (t < m.a || t >= m.b || inCard(t)) return null;
  const p = ANCH[String(Math.min(frame, LAST_SHOT))]?.[m.key];
  if (!p || p[0] < 0.04 || p[0] > 0.96 || p[1] < 0.04 || p[1] > 0.96) return null;
  const x = (p[0] + (m.dx ?? 0)) * size;
  const y = (p[1] + (m.dy ?? 0)) * size;
  const w = m.w ?? 210;
  const h = m.h ?? 140;
  const draw = clamp01((t - m.a) / 0.4);
  const o = clamp01((m.b - t) / 0.15);
  const tagS = spring({ frame: frame - fr(m.a) - 6, fps: FPS, config: { damping: 11, stiffness: 180 } });
  const tagAbove = y - h / 2 - 70 > 40;
  const tagY = tagAbove ? y - h / 2 - 66 : y + h / 2 + 12;
  const tagX = Math.max(40, Math.min(size - 40, x));
  return (
    <div style={{ opacity: o }}>
      <div style={{ position: "absolute", left: x - w / 2, top: y - h / 2, width: w, height: h, filter: "drop-shadow(0 2px 3px rgba(0,0,0,0.55))" }}>
        <HandEllipse h={draw} w={w} h2={h} />
      </div>
      {m.tag ? (
        <div
          style={{
            position: "absolute", left: tagX, top: tagY, transform: `translateX(-50%) scale(${tagS})`, transformOrigin: "50% 100%",
            background: K.red, color: "#fff", fontFamily: K.font, fontWeight: 800, fontSize: 36, padding: "6px 20px 2px",
            borderRadius: 10, whiteSpace: "nowrap", boxShadow: "0 6px 0 #8E0F04, 0 10px 20px rgba(0,0,0,0.35)",
          }}
        >
          {m.tag}
        </div>
      ) : null}
    </div>
  );
};

// ---------------------------------------------------------------- start sequence, engine, speed chips
const STEPS: Array<[number, number, Run[]]> = [
  [30.55, 32.65, [{ t: "ek baar", hl: "box" }, { t: " dabaiye" }]],
  [33.45, 35.35, [{ t: "phir " }, { t: "3–5 sec", hl: "box" }, { t: " daba ke rakhiye" }]],
];
const StepText: React.FC<{ t: number }> = ({ t }) => {
  const s = STEPS.find(([a, b]) => t >= a && t < b);
  if (!s) return null;
  const o = clamp01((s[1] - t) / 0.12);
  const hold = s === STEPS[1];
  const secs = hold ? Math.min(5, Math.floor(((t - s[0]) / (s[1] - s[0])) * 5.6)) : 0;
  return (
    <div style={{ opacity: o }}>
      <Typed lines={[s[2]]} start={fr(s[0])} cps={40} size={hold ? 64 : 76} color="#fff" y={110} shadow cursorUntil={fr(s[1])} />
      {hold ? <CountGrid total={5} value={secs} cols={5} cell={62} x={540 - (5 * 62 + 4 * 11) / 2} y={220} dark pop={secs - 1} /> : null}
    </div>
  );
};

const EngineBurst: React.FC<{ t: number }> = ({ t }) => {
  if (t < 35.4 || t > 37.6) return null;
  const o = interpolate(t, [35.4, 35.55, 37.1, 37.6], [0, 1, 1, 0], clamp);
  return (
    <>
      <Confetti n={26} seed={3} opacity={o} />
      <Pop at={fr(35.45)} ox={540} oy={190}>
        <div style={{ opacity: o }}>
          <div style={{ position: "absolute", left: 540, top: 150, transform: "translateX(-50%)", background: K.red, color: "#fff", fontFamily: K.font, fontWeight: 800, fontSize: 64, padding: "10px 36px 2px", borderRadius: 14, whiteSpace: "nowrap", boxShadow: "0 8px 0 #8E0F04" }}>
            vroom! engine on
          </div>
        </div>
      </Pop>
    </>
  );
};

const SpeedChips: React.FC<{ t: number }> = ({ t }) => {
  if (t < 98.0 || t > 104.2) return null;
  const o = clamp01((104.2 - t) / 0.2);
  const chip = (at: number, x: number, name: "turtle" | "rabbit", label: string) => (
    <Pop at={fr(at)} ox={x} oy={150}>
      <div style={{ position: "absolute", left: x - 150, top: 60, width: 300, height: 190, borderRadius: 26, background: "rgba(244,244,246,0.94)", boxShadow: "0 10px 30px rgba(0,0,0,0.35)" }}>
        <Pixel name={name} px={7} x={150} y={78} bob={3} />
        <div style={{ position: "absolute", left: 0, right: 0, top: 128, textAlign: "center", fontFamily: K.font, fontWeight: 800, fontSize: 38, color: K.ink }}>{label}</div>
      </div>
    </Pop>
  );
  return (
    <div style={{ opacity: o }}>
      {chip(98.05, 230, "rabbit", "high speed")}
      {t >= 100.2 ? chip(100.2, 850, "turtle", "low speed") : null}
    </div>
  );
};

// ---------------------------------------------------------------- ending
const Disclaimer: React.FC<{ t: number }> = ({ t }) => {
  const o = interpolate(t, [OUT_FILM, OUT_FILM + 0.3, OUT_FILM + DISC - 0.3, OUT_FILM + DISC], [0, 1, 1, 0], clamp);
  if (o <= 0) return null;
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <CardBg tone="dark" />
      <Img src={staticFile("jcb/logo_white.png")} style={{ position: "absolute", width: 210, left: 435, top: 170 }} />
      <Typed
        lines={[[{ t: "ye video ek " }, { t: "introduction", hl: "box" }, { t: " hai," }], [{ t: "training", hl: "strike" }, { t: " nahi." }]]}
        start={fr(OUT_FILM + 0.2)} cps={40} size={62} color="#fff" y={400} cursorUntil={fr(OUT_FILM + DISC)}
      />
      <div style={{ position: "absolute", left: 110, right: 110, top: 640, fontFamily: K.font, fontWeight: 500, fontSize: 27, color: "#b9bcc3", textAlign: "center", lineHeight: 1.45 }}>
        Heavy machinery sirf certified training ke baad, supervision mein aur apni machine ke JCB operator's manual ke hisaab se chalaiye.
        Dikhaya gaya: ISO control pattern. Control colours sirf samjhane ke liye hain.
      </div>
    </AbsoluteFill>
  );
};

export const JcbDocV7: React.FC = () => {
  usePoppins();
  const frame = useCurrentFrame();
  const { width: size } = useVideoConfig();
  const t = frame / FPS;
  const covered = t >= OUT_FILM + 0.31;
  const st = srcT(Math.min(t, OUT_FILM - 0.5 / FPS));
  const sf = Math.min(Math.round(st * FPS), LAST_SHOT);
  const pad = String(sf).padStart(5, "0");
  const endStart = fr(OUT_FILM + DISC);
  // overlays keyed to source time are rendered inside a Sequence shifted so their own frame == source frame
  const shift = frame - sf;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {covered ? null : (
        <>
          <Img src={staticFile(`jcb5/frames/f_${pad}.jpg`)} style={{ width: size, height: size }} />
          <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.22) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 70%, rgba(0,0,0,0.38) 100%)" }} />
          <Sequence from={shift} layout="none">
            {MARKS.map((m, i) => <TrackMark key={i} m={m} frame={sf} size={size} />)}
            <StepText t={st} />
            <EngineBurst t={st} />
            <SpeedChips t={st} />
          </Sequence>
          <Captions t={t} st={st} />
          <Sequence from={shift} layout="none">
            {CARDS.map((c, i) => <FullCard key={i} c={c} t={st} />)}
          </Sequence>
          <Watermark size={size} o={1} />
        </>
      )}
      <Disclaimer t={t} />
      {frame >= endStart ? <EndCardK start={endStart} clickAt={endStart + 38} /> : null}
      <AbsoluteFill style={{ background: "#000", opacity: interpolate(t, [V7_FRAMES / FPS - 0.25, V7_FRAMES / FPS], [0, 1], clamp) }} />
    </AbsoluteFill>
  );
};
