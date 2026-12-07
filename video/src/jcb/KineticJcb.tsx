/**
 * Kinetic-typography layer for the JCB v3 film, in the style of the user's "mindset mode" reference
 * (ported from the axle-counter reel's Kinetic.tsx, adapted to the 1080x1080 frame):
 * heavy lowercase Poppins typed on with a cursor, letters flying in, red highlight boxes, hand-drawn red
 * circles, strike-throughs, filling square grids, voxel pixel-art icons, pixel confetti, light-grey /
 * black / red cards, and an end card whose follow button is clicked by a pixel cursor.
 * No persistent "+follow" bar (user's standing preference); the corner logo stays.
 */
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Easing, Img, continueRender, delayRender, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import poppins from "./poppins.json";

export const S = 1080;
export const K = {
  red: "#E8331F",
  redDeep: "#C0010F",
  ink: "#141418",
  grey: "#C9CBD1",
  font: "Poppins, sans-serif",
};
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const ip = (f: number, i: [number, number], o: [number, number], ease = Easing.inOut(Easing.cubic)) =>
  interpolate(f, i, o, { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });
const rnd = (i: number) => {
  const x = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};

export const usePoppins = () => {
  const [handle] = useState(() => delayRender("poppins"));
  useEffect(() => {
    Promise.all(
      (poppins as Array<{ file: string; weight: string; range: string }>).map((f) => {
        const ff = new FontFace("Poppins", `url(${staticFile(f.file)})`, { weight: f.weight, unicodeRange: f.range });
        return ff.load().then((x) => (document as any).fonts.add(x));
      }),
    ).then(() => continueRender(handle));
  }, [handle]);
};

// ------------------------------------------------------------------ backgrounds
export const CardBg: React.FC<{ tone: "light" | "dark" | "red"; opacity?: number }> = ({ tone, opacity = 1 }) => (
  <AbsoluteFill
    style={{
      opacity,
      background:
        tone === "light"
          ? "radial-gradient(ellipse at 50% 42%, #F4F4F6 0%, #E3E4E8 55%, #CFD0D6 100%)"
          : tone === "dark"
            ? "radial-gradient(ellipse at 50% 42%, #26272C 0%, #141418 55%, #0A0A0C 100%)"
            : "radial-gradient(ellipse at 50% 42%, #F0472F 0%, #E3301C 55%, #B81F10 100%)",
    }}
  />
);

export const Confetti: React.FC<{ n?: number; seed?: number; opacity?: number }> = ({ n = 22, seed = 1, opacity = 1 }) => {
  const f = useCurrentFrame();
  const cols = [K.red, "#2B5BE0", "#F5B700", "#1BAA5A", K.ink, "#9A9CA5"];
  return (
    <AbsoluteFill style={{ pointerEvents: "none", opacity }}>
      {Array.from({ length: n }, (_, i) => {
        const r = (k: number) => rnd(seed * 100 + i * 7 + k);
        const x = r(1) * S + Math.sin(f / 40 + i) * 18;
        const y = ((r(2) * S + f * (0.6 + r(3) * 1.2)) % (S + 40)) - 20;
        const s = 9 + r(4) * 11;
        return <div key={i} style={{ position: "absolute", left: x, top: y, width: s, height: s, background: cols[i % cols.length], transform: `rotate(${f * (r(5) - 0.5) * 3}deg)`, opacity: 0.85 }} />;
      })}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ text
export type Run = { t: string; hl?: "box" | "red" | "circle" | "strike" };

/** typewriter lines; frames are composition frames. Highlights animate once their run is typed. */
export const Typed: React.FC<{
  lines: Run[][];
  start: number;
  cps?: number;
  size?: number;
  color?: string;
  y: number;
  align?: "center" | "left";
  x?: number;
  weight?: number;
  shadow?: boolean;
  cursorUntil?: number;
  lineGap?: number;
}> = ({ lines, start, cps = 24, size = 70, color = K.ink, y, align = "center", x = 60, weight = 800, shadow = false, cursorUntil, lineGap = 1.16 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const typed = Math.max(0, ((f - start) / fps) * cps);
  let idx = 0;
  let lastLine = 0;
  const out = lines.map((runs, li) => {
    const parts = runs.map((r, ri) => {
      const g = Array.from(r.t);
      const shown = Math.max(0, Math.min(g.length, Math.floor(typed - idx)));
      const doneAt = start + ((idx + g.length) / cps) * fps;
      idx += g.length;
      if (shown > 0) lastLine = li;
      const h = clamp01((f - doneAt - 3) / 8);
      return <HlRun key={ri} run={r} text={g.slice(0, shown).join("")} h={shown === g.length ? h : 0} size={size} />;
    });
    return { li, parts };
  });
  const blinkOn = Math.floor(f / 8) % 2 === 0;
  const showCursor = f >= start && (cursorUntil === undefined || f < cursorUntil) && (typed < idx || blinkOn);
  return (
    <div
      style={{
        position: "absolute",
        top: y,
        left: align === "center" ? 30 : x,
        right: align === "center" ? 30 : undefined,
        textAlign: align,
        fontFamily: K.font,
        fontWeight: weight,
        fontSize: size,
        lineHeight: lineGap,
        letterSpacing: "-0.01em",
        color,
        textShadow: shadow ? "0 4px 18px rgba(0,0,0,0.6), 0 1px 3px rgba(0,0,0,0.7)" : undefined,
      }}
    >
      {out.map(({ li, parts }) => (
        <div key={li} style={{ whiteSpace: "nowrap" }}>
          {parts}
          {showCursor && li === lastLine ? (
            <span style={{ display: "inline-block", width: size * 0.06, height: size * 0.9, background: color, marginLeft: 6, verticalAlign: "-0.08em" }} />
          ) : null}
        </div>
      ))}
    </div>
  );
};

export const HlRun: React.FC<{ run: Run; text: string; h: number; size: number }> = ({ run, text, h, size }) => {
  if (!run.hl) return <span style={{ whiteSpace: "pre" }}>{text}</span>;
  if (run.hl === "red") return <span style={{ color: K.red, whiteSpace: "pre" }}>{text}</span>;
  if (run.hl === "box")
    return (
      <span style={{ position: "relative", display: "inline-block", whiteSpace: "pre", color: h > 0.3 ? "#fff" : undefined }}>
        <span
          style={{
            position: "absolute",
            left: -size * 0.12,
            right: -size * 0.12,
            top: size * 0.06,
            bottom: -size * 0.02,
            background: K.red,
            transformOrigin: "left center",
            transform: `scaleX(${Easing.out(Easing.cubic)(h)})`,
            borderRadius: 4,
          }}
        />
        <span style={{ position: "relative" }}>{text}</span>
      </span>
    );
  if (run.hl === "circle")
    return (
      <span style={{ position: "relative", display: "inline-block", whiteSpace: "pre" }}>
        <span style={{ color: h > 0 ? K.red : undefined }}>{text}</span>
        <HandCircle h={h} style={{ left: "-14%", top: "-6%", width: "128%", height: "112%" }} />
      </span>
    );
  return (
    <span style={{ position: "relative", display: "inline-block", whiteSpace: "pre", opacity: 1 - 0.35 * h }}>
      {text}
      <span
        style={{
          position: "absolute",
          left: -6,
          right: -6,
          top: "50%",
          height: size * 0.08,
          background: K.red,
          transformOrigin: "left center",
          transform: `scaleX(${Easing.out(Easing.cubic)(h)}) rotate(-2deg)`,
        }}
      />
    </span>
  );
};

/** hand-drawn red ellipse that draws itself (h: 0..1) */
export const HandCircle: React.FC<{ h: number; style: React.CSSProperties; width?: number }> = ({ h, style, width = 3.4 }) => (
  <svg viewBox="0 0 100 50" preserveAspectRatio="none" style={{ position: "absolute", overflow: "visible", ...style }}>
    <path
      d="M58,6 C88,4 99,16 97,27 C95,40 72,47 48,46 C22,45 3,37 3,25 C3,12 24,4 50,5 C60,5 70,7 76,10"
      fill="none"
      stroke={K.red}
      strokeWidth={width}
      vectorEffect="non-scaling-stroke"
      strokeLinecap="round"
      pathLength={1}
      strokeDasharray={1}
      strokeDashoffset={1 - Easing.out(Easing.cubic)(clamp01(h))}
    />
  </svg>
);

/** letters scattered around the frame fly in, de-blur and lock into the word */
export const FlyWord: React.FC<{ text: string; start: number; y: number; size?: number; color?: string; box?: boolean; boxAt?: number; seed?: number }> = ({
  text,
  start,
  y,
  size = 170,
  color = K.ink,
  box = false,
  boxAt = 0,
  seed = 3,
}) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const g = Array.from(text);
  const bh = box ? clamp01((f - boxAt) / 8) : 0;
  return (
    <div style={{ position: "absolute", top: y, left: 0, right: 0, display: "flex", justifyContent: "center" }}>
      <div style={{ position: "relative", display: "inline-flex", fontFamily: K.font, fontWeight: 800, fontSize: size, letterSpacing: -size * 0.04, lineHeight: 1.1 }}>
        {box ? (
          <div
            style={{
              position: "absolute",
              left: -size * 0.14,
              right: -size * 0.1,
              top: size * 0.12,
              bottom: size * 0.02,
              background: K.red,
              borderRadius: 6,
              transform: `scale(${Easing.out(Easing.back(1.8))(bh)})`,
            }}
          />
        ) : null}
        {g.map((c, i) => {
          const p = spring({ frame: f - start - i * 2, fps, config: { damping: 14, stiffness: 120 } });
          const dx = (rnd(seed + i) - 0.5) * 800 * (1 - p);
          const dy = (rnd(seed + i + 50) - 0.5) * 800 * (1 - p);
          const rot = (rnd(seed + i + 90) - 0.5) * 220 * (1 - p);
          return (
            <span
              key={i}
              style={{
                position: "relative",
                display: "inline-block",
                whiteSpace: "pre",
                color: box && bh > 0.5 ? "#fff" : color,
                transform: `translate(${dx}px, ${dy}px) rotate(${rot}deg) scale(${0.5 + 0.5 * clamp01(p)})`,
                filter: `blur(${(1 - clamp01(p)) * 10}px)`,
                opacity: clamp01(p * 3),
              }}
            >
              {c}
            </span>
          );
        })}
      </div>
    </div>
  );
};

export const Pop: React.FC<{ at: number; ox: number; oy: number; children: React.ReactNode }> = ({ at, ox, oy, children }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (f < at) return null;
  const p = spring({ frame: f - at, fps, config: { damping: 11, stiffness: 170 } });
  return <AbsoluteFill style={{ transformOrigin: `${ox}px ${oy}px`, transform: `scale(${p})`, pointerEvents: "none" }}>{children}</AbsoluteFill>;
};

// ------------------------------------------------------------------ pixel art (voxel look)
const PIX: Record<string, { rows: string[]; pal: Record<string, string> }> = {
  excavator: {
    rows: [
      "..............KKKK......",
      ".............KYYYYK.....",
      "............KYYKKYYK....",
      "...........KYYK..KYYK...",
      "..........KYYK....KYK...",
      ".KKKKKK..KYYK.....KYK...",
      ".KBBBBK.KYYK......KYK...",
      ".KBBBBKKYYK......KKYKK..",
      "KKKKKKKKKKKK.....KGGGGK.",
      "KYYYYYYYYYYK......KGGK..",
      "KYYKKKKYYYYK.......KK...",
      "KKKKKKKKKKKK............",
      ".KDDDDDDDDK.............",
      "KDWDDWDDWDDK............",
      ".KDDDDDDDDK.............",
    ],
    pal: { K: "#1B1B20", Y: "#F4C400", B: "#8FD3FF", G: "#AEB3BD", D: "#3A3D44", W: "#9A9DA6" },
  },
  joystick: {
    rows: ["..KKK..", ".KPPPK.", ".KPWPK.", ".KPPPK.", "..KPK..", "..KPK..", ".KKKKK.", "KGGGGGK", "KKKKKKK"],
    pal: { K: "#1B1B20", P: "#8A4FE0", W: "#C9B3F5", G: "#55585F" },
  },
  turtle: {
    rows: [
      "....KKKKK......",
      "..KKGgGgGKK....",
      ".KGgGGgGGgGK.KK",
      "KGGgGGgGGgGGKGGK",
      "KGGGGGGGGGGGKGWK",
      "KKKKKKKKKKKKKGGK",
      ".KG.KG..KG.KKKK.",
      ".KK.KK..KK......",
    ],
    pal: { K: "#1B1B20", G: "#22B04A", g: "#167A32", W: "#FFFFFF" },
  },
  rabbit: {
    rows: [
      ".KK.KK....",
      ".KWKKWK...",
      ".KPKKPK...",
      ".KWWWWWK..",
      "KWWKWWKWK.",
      "KWWWWWWRK.",
      ".KWWWWWWKK",
      "..KWWWWWWK",
      "..KWWWWWWK",
      "...KK..KK.",
    ],
    pal: { K: "#1B1B20", W: "#F2F3F5", P: "#F2A0B4", R: "#E8331F" },
  },
  heart: {
    rows: [".KK.KK.", "KRRKRRK", "KRWRRRK", "KRRRRRK", ".KRRRK.", "..KRK..", "...K..."],
    pal: { K: "#1B1B20", R: "#E8331F", W: "#FFFFFF" },
  },
  power: {
    rows: ["...KK...", ".K.PP.K.", "KP.PP.PK", "KP.KK.PK", "KP....PK", "KPP..PPK", ".KPPPPK.", "..KKKK.."],
    pal: { K: "#1B1B20", P: "#E0359A" },
  },
  cursor: {
    rows: ["K.......", "KK......", "KWK.....", "KWWK....", "KWWWK...", "KWWWWK..", "KWWWWWK.", "KWWKKKKK", "KWK.....", "KK......", "K......."],
    pal: { K: "#1B1B20", W: "#FFFFFF" },
  },
};
export type PixName = keyof typeof PIX;

export const Pixel: React.FC<{ name: PixName; px: number; x: number; y: number; depth?: number; bob?: number }> = ({ name, px, x, y, depth = 0.35, bob = 0 }) => {
  const f = useCurrentFrame();
  const art = PIX[name];
  const cols = Math.max(...art.rows.map((r) => r.length));
  const w = cols * px;
  const h = art.rows.length * px;
  const d = px * depth;
  const dy = Math.sin(f / 14) * bob;
  return (
    <svg width={w + d + 2} height={h + d + 2} style={{ position: "absolute", left: x - w / 2, top: y - h / 2 + dy, overflow: "visible" }}>
      {art.rows.map((r, j) => r.split("").map((c, i) => (c === "." ? null : <rect key={`d${i}-${j}`} x={i * px + d} y={j * px + d} width={px} height={px} fill="#000" opacity={0.28} />)))}
      {art.rows.map((r, j) => r.split("").map((c, i) => (c === "." ? null : <rect key={`${i}-${j}`} x={i * px} y={j * px} width={px + 0.6} height={px + 0.6} fill={art.pal[c]} />)))}
      {art.rows.map((r, j) => <rect key={`s${j}`} x={0} y={j * px + px * 0.82} width={w} height={px * 0.1} fill="#000" opacity={0.08} />)}
    </svg>
  );
};

// ------------------------------------------------------------------ count grid
export const CountGrid: React.FC<{ total: number; value: number; cols: number; cell: number; x: number; y: number; dark?: boolean; pop?: number }> = ({
  total,
  value,
  cols,
  cell,
  x,
  y,
  dark = false,
  pop = -1,
}) => {
  const gap = cell * 0.18;
  return (
    <div style={{ position: "absolute", left: x, top: y }}>
      {Array.from({ length: total }, (_, i) => {
        const on = i < value;
        const s = i === pop ? 1.18 : 1;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: (i % cols) * (cell + gap),
              top: Math.floor(i / cols) * (cell + gap),
              width: cell,
              height: cell,
              borderRadius: 4,
              transform: `scale(${s})`,
              background: on ? K.red : dark ? "rgba(255,255,255,0.16)" : "rgba(20,20,24,0.12)",
              boxShadow: on ? "0 4px 0 rgba(120,10,0,0.55)" : undefined,
            }}
          />
        );
      })}
    </div>
  );
};

// ------------------------------------------------------------------ end card (square)
export const EndCardK: React.FC<{ start: number; clickAt: number }> = ({ start, clickAt }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const logo = spring({ frame: f - start - 4, fps, config: { damping: 12, stiffness: 140 } });
  const btn = spring({ frame: f - start - 18, fps, config: { damping: 10, stiffness: 180 } });
  const curT = ip(f, [clickAt - 20, clickAt], [0, 1], Easing.out(Easing.cubic));
  const press = 1 - 0.1 * Math.sin(Math.PI * ip(f, [clickAt, clickAt + 6], [0, 1]));
  const clicked = f >= clickAt + 3;
  const cx = 820 + (690 - 820) * curT;
  const cy = 1000 + (818 - 1000) * curT;
  const icons: [PixName, number, number, number, number][] = [
    ["excavator", 8, 190, 170, 4],
    ["joystick", 10, 900, 170, 8],
    ["rabbit", 9, 170, 900, 12],
    ["heart", 14, 910, 910, 16],
  ];
  return (
    <AbsoluteFill>
      <CardBg tone="light" />
      <Confetti n={16} seed={9} />
      {icons.map(([n, px, x, y, at], i) => (
        <Pop key={i} at={start + at} ox={x} oy={y}>
          <Pixel name={n} px={px} x={x} y={y} bob={5} />
        </Pop>
      ))}
      <div style={{ position: "absolute", top: 220, left: 0, right: 0, display: "flex", flexDirection: "column", alignItems: "center", transform: `scale(${logo})` }}>
        <div style={{ width: 150, height: 150, borderRadius: 999, background: K.redDeep, display: "flex", alignItems: "center", justifyContent: "center", boxShadow: "0 16px 40px rgba(192,1,15,0.35)" }}>
          <Img src={staticFile("jcb/k/justknowit-brain.png")} style={{ height: 96 }} />
        </div>
        <Img src={staticFile("jcb/k/justknowit-text.png")} style={{ height: 72, marginTop: 34, filter: "brightness(0)" }} />
        <div style={{ fontFamily: K.font, fontWeight: 700, fontSize: 36, color: K.ink, marginTop: 20 }}>
          <span style={{ color: K.red }}>curiosity</span> starts here.
        </div>
      </div>
      <div
        style={{
          position: "absolute",
          left: 540,
          top: 800,
          transform: `translate(-50%, -50%) scale(${btn * press})`,
          background: clicked ? K.ink : K.red,
          color: "#fff",
          fontFamily: K.font,
          fontWeight: 800,
          fontSize: 58,
          padding: "16px 64px 8px",
          borderRadius: 18,
          boxShadow: clicked ? "0 6px 0 #000" : "0 10px 0 #8E0F04",
        }}
      >
        {clicked ? "following ✓" : "follow"}
      </div>
      {f >= clickAt - 22 ? <Pixel name="cursor" px={8} x={cx + 36} y={cy + 40} depth={0.25} /> : null}
    </AbsoluteFill>
  );
};
