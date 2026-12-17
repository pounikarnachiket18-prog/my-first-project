import React from "react";
import { AbsoluteFill, Audio, Img, staticFile, useCurrentFrame, interpolate, Sequence } from "remotion";
import { continueRender, delayRender } from "remotion";
import captionsEn from "../captions.json";
import captionsHi from "../captions_hi.json";
import { POPPINS800, JBMONO700, MUKTA800 } from "./fontdata";
import labelsS07 from "../public/labels/S07.json";
import labelsS12 from "../public/labels/S12.json";
import labelsS19 from "../public/labels/S19.json";

const fontFamily = "PoppinsXB", mono = "JBMono", hindiFamily = "MuktaXB";
const b64buf = (b: string) => Uint8Array.from(atob(b), (c) => c.charCodeAt(0)).buffer;
if (typeof window !== "undefined") {
  const h = delayRender("fonts", { timeoutInMilliseconds: 120000 });
  const faces = [new FontFace(fontFamily, b64buf(POPPINS800), { weight: "800" }),
                 new FontFace(mono, b64buf(JBMONO700), { weight: "700" }),
                 new FontFace(hindiFamily, b64buf(MUKTA800), { weight: "800" })];
  Promise.all(faces.map((ff) => ff.load())).then((ls) => { ls.forEach((x) => document.fonts.add(x)); continueRender(h); })
    .catch((e) => { console.error("font load failed", e); continueRender(h); });
}

export const TOTAL = 1612;
const W = 1080, H = 1920;
// shot boundaries (frames) - must match blender/motion.py SHOTS
const CUTS = [152, 198, 243, 299, 330, 420, 516, 580, 645, 720, 798, 876, 1080, 1161, 1219, 1288, 1322, 1372, 1500];
const SHOT_START = [0, ...CUTS];
// clean hard cuts throughout (no artificial whip blur), as in the reference
const HARD = new Set(CUTS);
const WHIP = 4; // frames either side of a cut

const shotOf = (f: number) => {
  let i = 0;
  while (i < CUTS.length && f >= CUTS[i]) i++;
  return i;
};
const frameSrc = (f: number) => {
  const s = shotOf(f);
  return staticFile(`frames/S${String(s + 1).padStart(2, "0")}/${String(f).padStart(4, "0")}.jpg`);
};

// ---------- footage with 2D whip-pan transitions ----------
const Footage: React.FC<{ f: number }> = ({ f }) => {
  let k = 0, dir = 1;
  for (let i = 0; i < CUTS.length; i++) {
    const c = CUTS[i];
    if (HARD.has(c)) continue;
    const d = i % 2 === 0 ? 1 : -1;
    if (f >= c - WHIP && f < c) { k = (f - (c - WHIP) + 1) / WHIP; dir = -d; }
    if (f >= c && f < c + WHIP) { k = (c + WHIP - f) / WHIP; dir = d; }
  }
  const src = frameSrc(f);
  if (k <= 0) return <Img src={src} style={{ width: W, height: H }} />;
  const e = k * k;
  const shift = dir * e * W * 0.14;
  const n = 9, spread = e * W * 0.12;
  // scale copies so the largest horizontal offset never exposes an edge
  const sc = 1.02 + (2 * (Math.abs(shift) + spread / 2)) / W;
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      {Array.from({ length: n }).map((_, j) => (
        <Img key={j} src={src}
          style={{ position: "absolute", width: W * sc, height: H * sc, left: -W * (sc - 1) / 2, top: -H * (sc - 1) / 2,
            transform: `translateX(${shift + (j / (n - 1) - 0.5) * spread}px)`,
            opacity: j === 0 ? 1 : 1 / (j + 1) }} />
      ))}
    </AbsoluteFill>
  );
};

// ---------- captions ----------
type Word = { w: string; t: number; hl: boolean };
type Phrase = { start: number; end: number; words: Word[] };
type Lang = "en" | "hi";
const Captions: React.FC<{ f: number; lang: Lang }> = ({ f, lang }) => {
  const t = f / 30;
  const hi = lang === "hi";
  const ph = ((hi ? captionsHi : captionsEn) as Phrase[]).find((p) => t >= p.start && t < p.end);
  if (!ph) return null;
  return (
    <div style={{ position: "absolute", top: H * 0.735, width: W, display: "flex", justifyContent: "center",
      flexWrap: "wrap", gap: "0 22px", padding: "0 60px", boxSizing: "border-box" }}>
      {ph.words.filter((w) => t >= w.t).map((w, i) => {
        const age = f - Math.round(w.t * 30);
        const s = interpolate(age, [0, 3], [0.82, 1], { extrapolateRight: "clamp" });
        return (
          <span key={i} style={{ fontFamily: hi ? hindiFamily : fontFamily, fontWeight: 800, fontSize: hi ? 84 : 76, lineHeight: hi ? 1.3 : 1.15,
            color: w.hl ? "#FFD60A" : "#FFFFFF", WebkitTextStroke: "11px #000", paintOrder: "stroke fill",
            textShadow: "0 5px 10px rgba(0,0,0,0.45)", transform: `scale(${s})`, display: "inline-block",
            letterSpacing: -0.5 }}>{w.w}</span>
        );
      })}
    </div>
  );
};

// ---------- 3D-anchored labels ----------
type Label = { text: string; f_in: number; f_out: number; pts: Record<string, [number, number, number]> };
const LABELS: Label[] = [...(labelsS07 as Label[]), ...(labelsS12 as Label[]), ...(labelsS19 as Label[])];
const Labels: React.FC<{ f: number }> = ({ f }) => (
  <>
    {LABELS.filter((l) => f >= l.f_in && f < l.f_out && l.pts[String(f)]).map((l, i) => {
      const [x, y] = l.pts[String(f)];
      const ax = x * W, ay = (1 - y) * H;
      const age = f - l.f_in;
      const grow = interpolate(age, [0, 8], [0, 1], { extrapolateRight: "clamp" });
      const tw = interpolate(age, [4, 4 + l.text.length * 1.2], [0, l.text.length], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
      const bw = l.text.length * 31 + 44, bh = 70;
      let bx = ax + 70, by = ay - 420;
      bx = Math.min(Math.max(bx, 40), W - bw - 40);
      by = Math.min(Math.max(by, 200), H * 0.66);
      const lx = bx, ly = by + bh;
      const ex = lx + (ax - lx) * grow, ey = ly + (ay - ly) * grow;
      return (
        <React.Fragment key={i}>
          <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0 }}>
            <line x1={lx} y1={ly} x2={ex} y2={ey} stroke="#5FF5F0" strokeWidth={4} strokeDasharray="12 9" />
            {grow >= 1 && <circle cx={ax} cy={ay} r={10} fill="#5FF5F0" stroke="#0B2A2E" strokeWidth={3} />}
          </svg>
          <div style={{ position: "absolute", left: bx, top: by, width: bw, height: bh, background: "rgba(16,32,38,0.82)",
            borderLeft: "6px solid #5FF5F0", display: "flex", alignItems: "center", paddingLeft: 18, boxSizing: "border-box",
            opacity: interpolate(age, [0, 4], [0, 1], { extrapolateRight: "clamp" }) }}>
            <span style={{ fontFamily: mono, fontWeight: 700, fontSize: 44, color: "#7CFAF5", letterSpacing: 2, whiteSpace: "pre" }}>
              {l.text.slice(0, Math.floor(tw))}
            </span>
          </div>
        </React.Fragment>
      );
    })}
  </>
);

// JUST KNOW IT channel badge, top-left on every frame (Hindi version)
const Brand: React.FC = () => (
  <Img src={staticFile("brand/justknowit-white.png")} style={{ position: "absolute", left: 48, top: 72, width: 230,
    opacity: 0.92, filter: "drop-shadow(0 2px 3px rgba(0,0,0,0.55)) drop-shadow(0 0 10px rgba(0,0,0,0.25))" }} />
);

const Frame: React.FC<{ offset: number; lang: Lang }> = ({ offset, lang }) => {
  const f = useCurrentFrame() + offset;
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <Footage f={f} />
      <Labels f={f} />
      {lang === "hi" && <Brand />}
      <Captions f={f} lang={lang} />
    </AbsoluteFill>
  );
};

export const BladeLifter: React.FC<{ from: number; to: number; lang?: Lang }> = ({ from, to, lang = "en" }) => (
  <AbsoluteFill>
    <Sequence from={0} durationInFrames={to - from}>
      <Frame offset={from} lang={lang} />
    </Sequence>
    <Audio src={staticFile(lang === "hi" ? "mix_hindi.wav" : "mix.wav")} startFrom={from} />
  </AbsoluteFill>
);
