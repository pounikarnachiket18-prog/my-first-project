/**
 * Kinetic-typography motion graphics in the style of the user's "mindset mode" reference:
 * heavy lowercase Poppins, typewriter reveals with a cursor, letters flying in, red highlight
 * boxes, hand-drawn red circles, strike-throughs, filling square grids, pixel-art icons with a
 * voxel extrusion, pixel confetti, light-grey / black cards and a "+follow" pill.
 */
import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { W, H, clamp01 } from "../theme";

export const K = {
  red: "#E8331F",
  redDeep: "#C0010F",
  ink: "#141418",
  grey: "#C9CBD1",
  green: "#22C36B",
  font: "Poppins, Hind, sans-serif",
};

export const ip = (f: number, i: [number, number], o: [number, number], ease = Easing.inOut(Easing.cubic)) =>
  interpolate(f, i, o, { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });

const seg = (s: string) =>
  typeof Intl !== "undefined" && (Intl as any).Segmenter
    ? Array.from(new (Intl as any).Segmenter("hi", { granularity: "grapheme" }).segment(s), (x: any) => x.segment as string)
    : Array.from(s);

const rnd = (i: number) => {
  const x = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};

// ------------------------------------------------------------------ backgrounds
export const CardBg: React.FC<{ tone: "light" | "dark" | "red" }> = ({ tone }) => (
  <AbsoluteFill
    style={{
      background:
        tone === "light"
          ? "radial-gradient(ellipse at 50% 42%, #F4F4F6 0%, #E3E4E8 55%, #CFD0D6 100%)"
          : tone === "dark"
            ? "radial-gradient(ellipse at 50% 42%, #26272C 0%, #141418 55%, #0A0A0C 100%)"
            : "radial-gradient(ellipse at 50% 42%, #F0472F 0%, #E3301C 55%, #B81F10 100%)",
    }}
  />
);

/** drifting pixel confetti (small coloured squares) */
export const Confetti: React.FC<{ n?: number; seed?: number; opacity?: number }> = ({ n = 26, seed = 1, opacity = 1 }) => {
  const f = useCurrentFrame();
  const cols = [K.red, "#2B5BE0", "#F5B700", "#1BAA5A", K.ink, "#9A9CA5"];
  return (
    <AbsoluteFill style={{ pointerEvents: "none", opacity }}>
      {Array.from({ length: n }, (_, i) => {
        const r = (k: number) => rnd(seed * 100 + i * 7 + k);
        const x = r(1) * W + Math.sin(f / 40 + i) * 20;
        const y = ((r(2) * H + f * (0.6 + r(3) * 1.2)) % (H + 40)) - 20;
        const s = 10 + r(4) * 12;
        return (
          <div
            key={i}
            style={{ position: "absolute", left: x, top: y, width: s, height: s, background: cols[i % cols.length], transform: `rotate(${f * (r(5) - 0.5) * 3}deg)`, opacity: 0.85 }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ text pieces
type Run = { t: string; hl?: "box" | "red" | "circle" | "strike" | "green" | "greenbox" };

/**
 * Typewriter line(s). `runs` are typed in order at `cps` graphemes per second from `start`.
 * Highlights animate once their run has finished typing.
 */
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
  hlDelay?: number;
}> = ({ lines, start, cps = 22, size = 78, color = K.ink, y, align = "center", x = 70, weight = 800, shadow = false, cursorUntil, lineGap = 1.18, hlDelay = 4 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const typed = Math.max(0, ((f - start) / fps) * cps);
  let idx = 0;
  let lastLine = 0;
  const out = lines.map((runs, li) => {
    const parts = runs.map((r, ri) => {
      const g = seg(r.t);
      const shown = Math.max(0, Math.min(g.length, Math.floor(typed - idx)));
      const doneAt = start + ((idx + g.length) / cps) * fps;
      idx += g.length;
      if (shown > 0) lastLine = li;
      const txt = g.slice(0, shown).join("");
      const h = clamp01((f - doneAt - hlDelay) / 8);
      return <HlRun key={ri} run={r} text={txt} h={shown === g.length ? h : 0} size={size} />;
    });
    return { li, parts };
  });
  const total = idx;
  const blinkOn = Math.floor(f / 8) % 2 === 0;
  const showCursor = f >= start && (cursorUntil === undefined || f < cursorUntil) && (typed < total || blinkOn);
  return (
    <div
      style={{
        position: "absolute",
        top: y,
        left: align === "center" ? 40 : x,
        right: align === "center" ? 40 : undefined,
        textAlign: align,
        fontFamily: K.font,
        fontWeight: weight,
        fontSize: size,
        lineHeight: lineGap,
        letterSpacing: "-0.01em",
        wordSpacing: "0.1em",
        color,
        textShadow: shadow ? "0 4px 18px rgba(0,0,0,0.55), 0 1px 3px rgba(0,0,0,0.6)" : undefined,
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

const HlRun: React.FC<{ run: Run; text: string; h: number; size: number }> = ({ run, text, h, size }) => {
  if (!run.hl) return <span>{text}</span>;
  if (run.hl === "red") return <span style={{ color: K.red }}>{text}</span>;
  if (run.hl === "green") return <span style={{ color: K.green }}>{text}</span>;
  if (run.hl === "box" || run.hl === "greenbox")
    return (
      <span style={{ position: "relative", display: "inline-block", color: h > 0.3 ? "#fff" : undefined }}>
        <span
          style={{
            position: "absolute",
            left: -size * 0.12,
            right: -size * 0.12,
            top: size * 0.06,
            bottom: -size * 0.02,
            background: run.hl === "box" ? K.red : K.green,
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
      <span style={{ position: "relative", display: "inline-block" }}>
        <span style={{ color: h > 0 ? K.red : undefined }}>{text}</span>
        <svg
          viewBox="0 0 100 50"
          preserveAspectRatio="none"
          style={{ position: "absolute", left: "-14%", top: "-6%", width: "128%", height: "112%", overflow: "visible" }}
        >
          <path
            d="M58,6 C88,4 99,16 97,27 C95,40 72,47 48,46 C22,45 3,37 3,25 C3,12 24,4 50,5 C60,5 70,7 76,10"
            fill="none"
            stroke={K.red}
            strokeWidth={3.2}
            vectorEffect="non-scaling-stroke"
            strokeLinecap="round"
            pathLength={1}
            strokeDasharray={1}
            strokeDashoffset={1 - Easing.out(Easing.cubic)(h)}
          />
        </svg>
      </span>
    );
  // strike
  return (
    <span style={{ position: "relative", display: "inline-block", opacity: 1 - 0.35 * h }}>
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
  const g = seg(text);
  const bh = box ? clamp01((f - boxAt) / 8) : 0;
  return (
    <div style={{ position: "absolute", top: y, left: 0, right: 0, display: "flex", justifyContent: "center" }}>
      <div style={{ position: "relative", display: "inline-flex", fontFamily: K.font, fontWeight: 800, fontSize: size, letterSpacing: -size * 0.04, lineHeight: 1.1 }}>
        {box ? (
          <div
            style={{
              position: "absolute",
              left: -size * 0.14,
              right: -size * 0.14,
              top: size * 0.12,
              bottom: size * 0.02,
              background: K.red,
              borderRadius: 6,
              transform: `scale(${Easing.out(Easing.back(1.8))(bh)})`,
            }}
          />
        ) : null}
        {g.map((c, i) => {
          const d = i * 2;
          const p = spring({ frame: f - start - d, fps, config: { damping: 14, stiffness: 120 } });
          const dx = (rnd(seed + i) - 0.5) * 900 * (1 - p);
          const dy = (rnd(seed + i + 50) - 0.5) * 1100 * (1 - p);
          const rot = (rnd(seed + i + 90) - 0.5) * 220 * (1 - p);
          const blur = (1 - clamp01(p)) * 10;
          return (
            <span
              key={i}
              style={{
                position: "relative",
                display: "inline-block",
                whiteSpace: "pre",
                color: box && bh > 0.5 ? "#fff" : color,
                transform: `translate(${dx}px, ${dy}px) rotate(${rot}deg) scale(${0.5 + 0.5 * clamp01(p)})`,
                filter: `blur(${blur}px)`,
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

/** pop-in block: scales with overshoot about (ox, oy) in frame pixels */
export const Pop: React.FC<{ at: number; ox?: number; oy?: number; children: React.ReactNode }> = ({ at, ox = 540, oy = 960, children }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: f - at, fps, config: { damping: 11, stiffness: 170 } });
  if (f < at) return null;
  return <AbsoluteFill style={{ transformOrigin: `${ox}px ${oy}px`, transform: `scale(${p})`, pointerEvents: "none" }}>{children}</AbsoluteFill>;
};

// ------------------------------------------------------------------ pixel art (voxel look)
const PIX: Record<string, { rows: string[]; pal: Record<string, string> }> = {
  wheelset: {
    rows: [
      ".KKKK..............KKKK.",
      "KGGGGK............KGGGGK",
      "KGWGGK............KGWGGK",
      "KGWGGKKKKKKKKKKKKKKGWGGK",
      "KGWGGRRRRRRRRRRRRRRGWGGK",
      "KGWGGKKKKKKKKKKKKKKGWGGK",
      "KGWGGK............KGWGGK",
      "KGGGGK............KGGGGK",
      "KKKKKKK..........KKKKKKK",
      "DDDDDDDD........DDDDDDDD",
    ],
    pal: { K: "#1B1B20", G: "#AEB3BD", W: "#E9EAEE", R: "#E8331F", D: "#55585F" },
  },
  train: {
    rows: [
      "......KKKKKKKKKKKK..",
      "....KKWWWWWWWWWWWK..",
      "...KWWWWWWWWWWWWWK..",
      "..KWWBBBBWWBBWBBWK..",
      ".KWWWBBBBWWBBWBBWK..",
      "KWWWWWWWWWWWWWWWWK..",
      "KNNNNNNNNNNNNNNNNK..",
      "KWWWWWWWWWWWWWWWWK..",
      ".KKKK.KK.KKKK.KK....",
    ],
    pal: { K: "#1B1B20", W: "#F2F3F5", B: "#2B5BE0", N: "#1E2E6E" },
  },
  signal: {
    rows: ["KKKKK", "KGGGK", "KGGGK", "KKKKK", "KYYYK", "KYYYK", "KKKKK", "KRRRK", "KRRRK", "KKKKK", "..A..", "..A..", "..A..", "..A.."],
    pal: { K: "#1B1B20", G: "#22C36B", Y: "#5A4A12", R: "#5A1A14", A: "#8A8D96" },
  },
  signalRed: {
    rows: ["KKKKK", "KGGGK", "KGGGK", "KKKKK", "KYYYK", "KYYYK", "KKKKK", "KRRRK", "KRRRK", "KKKKK", "..A..", "..A..", "..A..", "..A.."],
    pal: { K: "#1B1B20", G: "#123A22", Y: "#5A4A12", R: "#FF3B2A", A: "#8A8D96" },
  },
  heart: {
    rows: [".KK.KK.", "KRRKRRK", "KRWRRRK", "KRRRRRK", ".KRRRK.", "..KRK..", "...K..."],
    pal: { K: "#1B1B20", R: "#E8331F", W: "#FFFFFF" },
  },
  comment: {
    rows: ["KKKKKKKKK", "KWWWWWWWK", "KWKWKWKWK", "KWWWWWWWK", "KKKWKKKKK", "..KK.....", "..K......"],
    pal: { K: "#1B1B20", W: "#FFFFFF" },
  },
  cursor: {
    rows: ["K.......", "KK......", "KWK.....", "KWWK....", "KWWWK...", "KWWWWK..", "KWWWWWK.", "KWWKKKKK", "KWK.....", "KK......", "K......."],
    pal: { K: "#1B1B20", W: "#FFFFFF" },
  },
};

export const Pixel: React.FC<{ name: keyof typeof PIX; px: number; x: number; y: number; depth?: number; bob?: number; rot?: number }> = ({ name, px, x, y, depth = 0.35, bob = 0, rot = 0 }) => {
  const f = useCurrentFrame();
  const art = PIX[name];
  const w = art.rows[0].length * px;
  const h = art.rows.length * px;
  const d = px * depth;
  const dy = Math.sin(f / 14) * bob;
  return (
    <svg width={w + d + 2} height={h + d + 2} style={{ position: "absolute", left: x - w / 2, top: y - h / 2 + dy, overflow: "visible", transform: `rotate(${rot}deg)` }}>
      {/* extrusion (voxel depth) */}
      {art.rows.map((r, j) =>
        r.split("").map((c, i) =>
          c === "." ? null : <rect key={`d${i}-${j}`} x={i * px + d} y={j * px + d} width={px} height={px} fill="#000" opacity={0.28} />,
        ),
      )}
      {art.rows.map((r, j) =>
        r.split("").map((c, i) =>
          c === "." ? null : <rect key={`${i}-${j}`} x={i * px} y={j * px} width={px + 0.6} height={px + 0.6} fill={art.pal[c]} />,
        ),
      )}
      {/* scanline sheen like the reference's pixel icons */}
      {art.rows.map((r, j) => (
        <rect key={`s${j}`} x={0} y={j * px + px * 0.82} width={w} height={px * 0.1} fill="#000" opacity={0.08} />
      ))}
    </svg>
  );
};

// ------------------------------------------------------------------ count grid (reference: "votes cast this year")
export const CountGrid: React.FC<{
  total: number;
  value: number;
  cols: number;
  cell: number;
  x: number;
  y: number;
  color?: string;
  missing?: number; // index that never fills (blinks)
  dark?: boolean;
}> = ({ total, value, cols, cell, x, y, color = K.red, missing = -1, dark = false }) => {
  const f = useCurrentFrame();
  const gap = cell * 0.16;
  return (
    <div style={{ position: "absolute", left: x, top: y }}>
      {Array.from({ length: total }, (_, i) => {
        const on = i < value && i !== missing;
        const miss = i === missing && value >= total - 1;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: (i % cols) * (cell + gap),
              top: Math.floor(i / cols) * (cell + gap),
              width: cell,
              height: cell,
              borderRadius: 3,
              background: on ? color : miss ? (Math.floor(f / 6) % 2 ? "transparent" : "rgba(255,75,62,0.25)") : dark ? "rgba(255,255,255,0.12)" : "rgba(20,20,24,0.10)",
              border: miss ? `3px dashed ${K.red}` : undefined,
              boxSizing: "border-box",
            }}
          />
        );
      })}
    </div>
  );
};

export const BigNum: React.FC<{ v: number; x: number; y: number; size?: number; color?: string; label?: string; labelColor?: string; align?: "left" | "center" }> = ({
  v,
  x,
  y,
  size = 190,
  color = K.red,
  label,
  labelColor = K.ink,
}) => (
  <div style={{ position: "absolute", left: x, top: y, width: 420, textAlign: "center", fontFamily: K.font }}>
    {label ? <div style={{ fontWeight: 800, fontSize: 52, color: labelColor, letterSpacing: -1 }}>{label}</div> : null}
    <div style={{ fontWeight: 800, fontSize: size, lineHeight: 1, color, letterSpacing: -size * 0.04, fontVariantNumeric: "tabular-nums" }}>{v}</div>
  </div>
);

// ------------------------------------------------------------------ brand: "+follow" pill (every frame) and end card
export const FollowPill: React.FC<{ y?: number; dark?: boolean }> = ({ y = 92, dark = true }) => (
  <div style={{ position: "absolute", top: y, left: 0, right: 0, display: "flex", justifyContent: "center", pointerEvents: "none" }}>
    <div
      style={{
        display: "flex",
        alignItems: "center",
        gap: 14,
        padding: "8px 26px 8px 8px",
        borderRadius: 999,
        background: dark ? "rgba(20,20,24,0.88)" : "rgba(255,255,255,0.92)",
        border: `3px solid ${dark ? "rgba(255,255,255,0.85)" : "rgba(20,20,24,0.85)"}`,
        boxShadow: "0 8px 24px rgba(0,0,0,0.25)",
      }}
    >
      <div style={{ background: K.red, color: "#fff", fontFamily: K.font, fontWeight: 800, fontSize: 30, padding: "6px 20px 4px", borderRadius: 999 }}>+ follow</div>
      <div style={{ width: 44, height: 44, borderRadius: 99, background: K.redDeep, display: "flex", alignItems: "center", justifyContent: "center" }}>
        <Img src={staticFile("brand/justknowit-brain.png")} style={{ height: 30 }} />
      </div>
      <Img src={staticFile("brand/justknowit-text.png")} style={{ height: 30, filter: dark ? undefined : "brightness(0)" }} />
    </div>
  </div>
);

/** end card: grey, pixel icons, logo, "follow" button clicked by a pixel cursor */
export const EndCard: React.FC<{ clickAt: number }> = ({ clickAt }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const logo = spring({ frame: f - 4, fps, config: { damping: 12, stiffness: 140 } });
  const btn = spring({ frame: f - 22, fps, config: { damping: 10, stiffness: 180 } });
  const curT = ip(f, [clickAt - 22, clickAt], [0, 1], Easing.out(Easing.cubic));
  const press = 1 - 0.1 * Math.sin(Math.PI * ip(f, [clickAt, clickAt + 6], [0, 1]));
  const clicked = f >= clickAt + 3;
  const cx = 820 + (600 - 820) * curT;
  const cy = 1500 + (1262 - 1500) * curT;
  const icons: [keyof typeof PIX, number, number, number, number][] = [
    ["train", 13, 270, 470, 6],
    ["signal", 13, 850, 480, 10],
    ["wheelset", 11, 260, 1600, 18],
    ["heart", 17, 850, 1620, 28],
  ];
  return (
    <AbsoluteFill>
      <CardBg tone="light" />
      <Confetti n={18} seed={9} />
      {icons.map(([n, px, x, y, at], i) => (
        <Pop key={i} at={at} ox={x} oy={y}>
          <Pixel name={n} px={px} x={x} y={y} bob={6} />
        </Pop>
      ))}
      <div style={{ position: "absolute", top: 760, left: 0, right: 0, display: "flex", flexDirection: "column", alignItems: "center", transform: `scale(${logo})` }}>
        <div style={{ width: 170, height: 170, borderRadius: 999, background: K.redDeep, display: "flex", alignItems: "center", justifyContent: "center", boxShadow: "0 16px 40px rgba(192,1,15,0.35)" }}>
          <Img src={staticFile("brand/justknowit-brain.png")} style={{ height: 110 }} />
        </div>
        <Img src={staticFile("brand/justknowit-text.png")} style={{ height: 86, marginTop: 40, filter: "brightness(0)" }} />
        <div style={{ fontFamily: K.font, fontWeight: 700, fontSize: 38, color: K.ink, marginTop: 22 }}>
          <span style={{ color: K.red }}>curiosity</span> starts here.
        </div>
      </div>
      <div
        style={{
          position: "absolute",
          left: 540,
          top: 1262,
          transform: `translate(-50%, -50%) scale(${btn * press})`,
          background: clicked ? K.ink : K.red,
          color: "#fff",
          fontFamily: K.font,
          fontWeight: 800,
          fontSize: 64,
          padding: "18px 70px 10px",
          borderRadius: 18,
          boxShadow: clicked ? "0 6px 0 #000" : "0 10px 0 #8E0F04",
        }}
      >
        {clicked ? "following ✓" : "follow"}
      </div>
      {f >= clickAt - 24 ? <Pixel name="cursor" px={9} x={cx + 40} y={cy + 45} depth={0.25} /> : null}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ transitions
/** horizontal whip blur on the cut: envelope 0→1→0 around frame `at` */
export const whip = (f: number, at: number, half = 4) =>
  interpolate(f, [at - half, at, at + half], [0, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
