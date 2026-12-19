import React from "react";
import {
  AbsoluteFill,
  continueRender,
  delayRender,
  Audio,
  Img,
  interpolate,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import manifest from "./manifest.json";

// local font files (public/fonts, OFL) so rendering needs no network
const mont = "SBMontserrat";
const anton = "SBAnton";
if (typeof document !== "undefined") {
  const h = delayRender("fonts");
  Promise.all([
    new FontFace(mont, `url(${staticFile("fonts/Montserrat.ttf")})`, { weight: "100 900" }).load(),
    new FontFace(anton, `url(${staticFile("fonts/Anton-Regular.ttf")})`).load(),
  ]).then((faces) => {
    faces.forEach((ff) => document.fonts.add(ff));
    continueRender(h);
  });
}

export const SB_FRAMES = 643; // 21.44 s @ 30 fps
const YEL = "#FFD43B";
const HIT = 544; // front wheel hits the hidden hump (global frame)

const SHOTS: [string, number, number][] = [
  ["S01", 0, 89], ["S02", 90, 143], ["S03", 144, 224], ["S04", 225, 269], ["S05", 270, 359],
  ["S06", 360, 407], ["S07", 408, 449], ["S08", 450, 509], ["S09", 510, 530], ["S10", 531, 581], ["S11", 582, 642],
];

const M = manifest as { frames: Record<string, number[]>; preview?: number[]; vo: string | null };

/* --------------------------------------------------------------- 3D plate */
const nearest = (list: number[], f: number) => {
  let best = list[0];
  for (const x of list) {
    if (Math.abs(x - f) < Math.abs(best - f)) best = x;
  }
  return best;
};

const Plate: React.FC = () => {
  const f = useCurrentFrame();
  const shot = SHOTS.find(([, a, b]) => f >= a && f <= b) ?? SHOTS[SHOTS.length - 1];
  const real = M.frames[shot[0]] ?? [];
  const draft = (M.preview ?? []).filter((x) => x >= shot[1] && x <= shot[2]);
  const useReal = real.length > 0 && Math.abs(nearest(real, f) - f) <= 2;
  const list = useReal || !draft.length ? real : draft;
  const folder = useReal || !draft.length ? `renders/${shot[0]}` : "preview";
  if (!list.length) {
    return (
      <AbsoluteFill style={{ background: "#0b0d14", justifyContent: "center", alignItems: "center" }}>
        <div style={{ color: "#556", fontFamily: mont, fontSize: 40 }}>{shot[0]} rendering…</div>
      </AbsoluteFill>
    );
  }
  const n = nearest(list, f);
  const sinceCut = f - shot[1];
  const cutPunch = shot[1] > 0 ? interpolate(sinceCut, [0, 7], [0.07, 0], { extrapolateRight: "clamp" }) : 0;
  const gag = PUNCH.reduce((a, p) => a + interpolate(f - p, [0, 3, 12], [0, 0.06, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }), 0);
  const shakeA = interpolate(f - HIT, [0, 14], [26, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) * (f >= HIT ? 1 : 0);
  const sx = Math.sin(f * 2.7) * shakeA;
  const sy = Math.cos(f * 3.3) * shakeA;
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Img
        src={staticFile(`sb/${folder}/${String(n).padStart(4, "0")}.png`)}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `translate(${sx}px, ${sy}px) scale(${1.02 + cutPunch + gag})`,
          filter: "brightness(1.12) saturate(1.3) contrast(1.06)",
        }}
      />
    </AbsoluteFill>
  );
};

// zoom punches on the gags: green flag, red flag, paint bucket, "effort kaun karega", hit
const PUNCH = [100, 154, 300, 322, HIT];

/* --------------------------------------------------------------- grade, flash, grain */
const Finish: React.FC = () => {
  const f = useCurrentFrame();
  const flash = interpolate(f, [HIT, HIT + 1, HIT + 4], [0, 0.8, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return <AbsoluteFill style={{ background: "#fff", opacity: flash }} />;
};

/* --------------------------------------------------------------- captions */
type Cap = { from: number; to: number; text: string };
// *word* = yellow highlight
const CAPS: Cap[] = [
  { from: 4, to: 86, text: "India mein speed breaker bhi *do type* ke hote hain…" },
  { from: 92, to: 150, text: "Ek *green flag* — door se hi bata deta hai, “main hoon.”" },
  { from: 152, to: 224, text: "Aur ek bilkul *ex* jaisa — na koi signal, na koi warning." },
  { from: 228, to: 294, text: "Aur isko banane wale? Uske *bestie* log — party kar rahe hain." },
  { from: 296, to: 320, text: "Junior: “Sir, *paint?*”" },
  { from: 322, to: 359, text: "Saab: “*Effort* kaun karega, bro?”" },
  { from: 362, to: 448, text: "Design final: road ke rang ka. *Commitment issues* certified." },
  { from: 452, to: 536, text: "Didi ne toh poore *signals* diye — indicator bhi on…" },
  { from: 538, to: 590, text: "…aur usne phir bhi *ghost* kar diya." },
  { from: 592, to: 614, text: "Signals dono ne diye… bas *ek* ne hi samjhe." },
];

const chunk = (text: string) => {
  const words = text.split(" ");
  const out: string[][] = [];
  let cur: string[] = [];
  for (const w of words) {
    cur.push(w);
    if (cur.length >= 3 || /[,.?!…—”]$/.test(w.replace(/\*/g, ""))) {
      out.push(cur);
      cur = [];
    }
  }
  if (cur.length) out.push(cur);
  return out.filter((c) => !(c.length === 1 && c[0] === "—"));
};

const CaptionLine: React.FC<{ cap: Cap }> = ({ cap }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const chunks = chunk(cap.text);
  const len = (cap.to - cap.from) / chunks.length;
  const idx = Math.min(chunks.length - 1, Math.floor((f - cap.from) / len));
  const local = f - cap.from - idx * len;
  const pop = spring({ frame: local, fps, config: { damping: 10, stiffness: 260, mass: 0.5 } });
  return (
    <div
      style={{
        position: "absolute",
        left: 50,
        right: 50,
        top: 1180,
        textAlign: "center",
        transform: `scale(${0.6 + 0.4 * pop})`,
      }}
    >
      {chunks[idx].map((w, i) => {
        const hl = w.includes("*");
        return (
          <span
            key={i}
            style={{
              display: "inline-block",
              margin: "0 12px",
              fontFamily: mont,
              fontWeight: 900,
              fontSize: 96,
              lineHeight: 1.15,
              textTransform: "uppercase",
              color: hl ? YEL : "#fff",
              WebkitTextStroke: "5px #000",
              paintOrder: "stroke fill",
              textShadow: "0 7px 0 #000",
              transform: hl ? `rotate(-3deg) scale(${1 + 0.12 * pop})` : undefined,
            }}
          >
            {w.replace(/\*/g, "")}
          </span>
        );
      })}
    </div>
  );
};

const Hook: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (f > 88) return null;
  const s = spring({ frame: f, fps, config: { damping: 9, stiffness: 220 } });
  const wob = Math.sin(f / 4) * 1.5;
  return (
    <div style={{ position: "absolute", top: 260, left: 40, right: 40, display: "flex", justifyContent: "center" }}>
      <div
        style={{
          transform: `scale(${s}) rotate(${-2 + wob}deg)`,
          background: "#fff",
          color: "#000",
          fontFamily: mont,
          fontWeight: 900,
          fontSize: 66,
          padding: "18px 34px",
          borderRadius: 18,
          textAlign: "center",
          lineHeight: 1.15,
          boxShadow: "0 10px 0 rgba(0,0,0,0.35)",
        }}
      >
        Speed breaker = <span style={{ color: "#E11D2E" }}>EX</span> 🚩
        <div style={{ fontSize: 40, fontWeight: 700, marginTop: 6 }}>wait for the end 💀</div>
      </div>
    </div>
  );
};

/* --------------------------------------------------------------- meme tags */
const useIn = (from: number, to: number) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: f - from, fps, config: { damping: 12, stiffness: 200 } });
  const o = interpolate(f, [to - 5, to], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return { s, o, on: f >= from && f <= to };
};

const FlagTag: React.FC<{ from: number; to: number; green: boolean }> = ({ from, to, green }) => {
  const { s, o, on } = useIn(from, to);
  if (!on) return null;
  const col = green ? "#22C55E" : "#EF4444";
  return (
    <div style={{ position: "absolute", top: 250, left: 0, right: 0, display: "flex", flexDirection: "column", alignItems: "center", opacity: o }}>
      <div
        style={{
          transform: `scale(${s}) rotate(${green ? -3 : 3}deg)`,
          background: col,
          color: "#fff",
          fontFamily: anton,
          fontSize: 92,
          letterSpacing: 2,
          padding: "10px 38px",
          borderRadius: 18,
          boxShadow: "0 10px 0 rgba(0,0,0,0.35), 0 0 40px " + col,
        }}
      >
        {green ? "GREEN FLAG ✅" : "RED FLAG 🚩"}
      </div>
      <div
        style={{
          marginTop: 22,
          opacity: interpolate(s, [0.6, 1], [0, 1], { extrapolateLeft: "clamp" }),
          fontFamily: mont,
          fontWeight: 800,
          fontSize: 44,
          color: "#fff",
          background: "rgba(0,0,0,0.55)",
          padding: "8px 24px",
          borderRadius: 12,
        }}
      >
        {green ? "communicates clearly" : "no communication"}
      </div>
    </div>
  );
};

const Sticker: React.FC<{ from: number; to: number; top: number; rot?: number; bg?: string; color?: string; size?: number; children: React.ReactNode }> = ({
  from,
  to,
  top,
  rot = -2,
  bg = "#fff",
  color = "#111",
  size = 50,
  children,
}) => {
  const { s, o, on } = useIn(from, to);
  if (!on) return null;
  return (
    <div style={{ position: "absolute", top, left: 0, right: 0, display: "flex", justifyContent: "center", opacity: o }}>
      <div
        style={{
          transform: `scale(${s}) rotate(${rot}deg)`,
          background: bg,
          color,
          fontFamily: mont,
          fontWeight: 800,
          fontSize: size,
          padding: "14px 30px",
          borderRadius: 16,
          boxShadow: "0 8px 0 rgba(0,0,0,0.3)",
          maxWidth: 900,
          textAlign: "center",
        }}
      >
        {children}
      </div>
    </div>
  );
};

const StatusCard: React.FC<{ from: number; to: number }> = ({ from, to }) => {
  const { s, o, on } = useIn(from, to);
  if (!on) return null;
  return (
    <div style={{ position: "absolute", top: 240, left: 0, right: 0, display: "flex", justifyContent: "center", opacity: o }}>
      <div
        style={{
          transform: `translateY(${(1 - s) * -60}px)`,
          background: "rgba(255,255,255,0.96)",
          borderRadius: 26,
          padding: "26px 36px",
          width: 820,
          boxShadow: "0 14px 40px rgba(0,0,0,0.45)",
          fontFamily: mont,
        }}
      >
        <div style={{ fontSize: 30, fontWeight: 600, color: "#65676B" }}>Relationship status</div>
        <div style={{ fontSize: 58, fontWeight: 900, color: "#111", marginTop: 4 }}>It's complicated 💔</div>
        <div style={{ fontSize: 28, fontWeight: 600, color: "#65676B", marginTop: 8 }}>with: the road ☐ the paint ☐ the junior ☐</div>
      </div>
    </div>
  );
};

const LeftOnRead: React.FC<{ from: number; to: number }> = ({ from, to }) => {
  const { s, o, on } = useIn(from, to);
  const f = useCurrentFrame();
  if (!on) return null;
  return (
    <div style={{ position: "absolute", top: 250, left: 0, right: 0, display: "flex", flexDirection: "column", alignItems: "center", opacity: o }}>
      <div
        style={{
          transform: `scale(${s})`,
          alignSelf: "flex-end",
          marginRight: 120,
          background: "#FFB020",
          color: "#111",
          fontFamily: mont,
          fontWeight: 800,
          fontSize: 44,
          padding: "16px 28px",
          borderRadius: "28px 28px 6px 28px",
        }}
      >
        ⬅️ turning left, signal on
      </div>
      <div style={{ alignSelf: "flex-end", marginRight: 128, marginTop: 6, fontFamily: mont, fontWeight: 700, fontSize: 28, color: "#9fd3ff" }}>
        {f > from + 12 ? "Seen ✓✓" : "Delivered ✓"}
      </div>
      <div
        style={{
          marginTop: 30,
          transform: `scale(${spring({ frame: f - from - 14, fps: 30, config: { damping: 12 } })})`,
          fontFamily: anton,
          fontSize: 84,
          color: "#fff",
          textShadow: "0 6px 0 rgba(0,0,0,0.6)",
        }}
      >
        📍 LEFT ON READ
      </div>
    </div>
  );
};

/* --------------------------------------------------------------- brand */
const Watermark: React.FC = () => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 10, 606, 614], [0, 0.9, 0.9, 0], { extrapolateRight: "clamp" });
  return (
    <div
      style={{
        position: "absolute",
        top: 150,
        left: 60,
        opacity: o,
        fontFamily: anton,
        fontSize: 38,
        letterSpacing: 3,
        color: "#fff",
        textShadow: "0 2px 8px rgba(0,0,0,0.8)",
      }}
    >
      JUST <span style={{ color: YEL }}>KNOW</span> IT
    </div>
  );
};

const EndCard: React.FC = () => {
  const f = useCurrentFrame(); // local, starts at 0
  const { fps } = useVideoConfig();
  const a = spring({ frame: f, fps, config: { damping: 15, stiffness: 220 } });
  const b = spring({ frame: f - 6, fps, config: { damping: 10, stiffness: 200 } });
  const c = spring({ frame: f - 12, fps, config: { damping: 10, stiffness: 200 } });
  return (
    <AbsoluteFill style={{ alignItems: "center" }}>
      <div
        style={{
          marginTop: 300,
          transform: `scale(${a}) rotate(-3deg)`,
          background: YEL,
          color: "#000",
          fontFamily: mont,
          fontWeight: 900,
          fontSize: 52,
          padding: "18px 28px",
          borderRadius: 18,
          textAlign: "center",
          lineHeight: 1.2,
          boxShadow: "0 10px 0 rgba(0,0,0,0.35)",
          maxWidth: 900,
        }}
      >
        Asli rule: har breaker pe
        <br />
        PAINT + BOARD zaroori ⚠️
      </div>
      <div
        style={{
          marginTop: 760,
          transform: `scale(${b})`,
          background: "#E11D2E",
          color: "#fff",
          fontFamily: mont,
          fontWeight: 900,
          fontSize: 54,
          padding: "16px 40px",
          borderRadius: 60,
          boxShadow: "0 8px 0 rgba(0,0,0,0.35)",
        }}
      >
        Follow JUST KNOW IT 🔔
      </div>
      <div style={{ marginTop: 18, opacity: c, fontFamily: mont, fontWeight: 800, fontSize: 36, color: "#fff", textShadow: "0 3px 6px #000" }}>
        tag that friend who ignores signals 😂
      </div>
    </AbsoluteFill>
  );
};

/* --------------------------------------------------------------- composition */
export const SpeedBreaker: React.FC = () => {
  const f = useCurrentFrame();
  const voOn = Boolean(M.vo);
  // music ducks under the VO when one is supplied
  const musicVol = voOn ? 0.4 : 0.75;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Plate />
      <Finish />
      <Watermark />
      <Hook />
      <FlagTag from={100} to={150} green />
      <FlagTag from={154} to={224} green={false} />
      <Sticker from={230} to={292} top={260} rot={-2}>
        the friends who hype the toxic ex 🥂
      </Sticker>
      <Sticker from={300} to={358} top={250} rot={2} bg={YEL} size={64}>
        PAINT BUDGET ➜ SAMOSA 🥟
      </Sticker>
      <StatusCard from={366} to={446} />
      <Sticker from={462} to={534} top={260} rot={-2} bg="#111" color={YEL} size={54}>
        she gave ALL the signals 💛
      </Sticker>
      <LeftOnRead from={586} to={614} />
      {CAPS.map((c) => (f >= c.from && f <= c.to ? <CaptionLine key={c.from} cap={c} /> : null))}
      <Sequence from={612}>
        <EndCard />
      </Sequence>
      <Audio src={staticFile("sb/audio/music.wav")} volume={musicVol} />
      <Audio src={staticFile("sb/audio/sfx.wav")} volume={0.9} />
      {M.vo ? <Audio src={staticFile(`sb/audio/${M.vo}`)} volume={1} /> : null}
    </AbsoluteFill>
  );
};
