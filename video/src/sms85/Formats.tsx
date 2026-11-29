/** Final deliverables built on the caption-free warped render (public/render/reel85_nocap.mp4). */
import React from "react";
import { AbsoluteFill, Img, OffthreadVideo, staticFile, useCurrentFrame } from "remotion";
import { COL, Cat, DISPLAY, MONO, SANS, WORD } from "../sms/theme";
import { CAPS, VoCaptions, letterColor, toOrig } from "./Warp85";

const SRC = staticFile("render/reel85_nocap.mp4");
const BAND = "linear-gradient(0deg, rgba(0,0,0,0) 9%, rgba(0,0,0,0.72) 14.5%, rgba(0,0,0,0.72) 25%, rgba(0,0,0,0) 30.5%)";

/** 9:16 */
export const Vertical85: React.FC = () => {
  const t = useCurrentFrame() / 30;
  return (
    <AbsoluteFill style={{ background: "black" }}>
      <OffthreadVideo src={SRC} muted />
      <AbsoluteFill style={{ background: BAND }} />
      <VoCaptions t={t} />
    </AbsoluteFill>
  );
};

/** which chapter is on screen (original film seconds) */
const chapter = (o: number): Cat | null => (o >= 27 && o < 36 ? "G" : o >= 36 && o < 41 ? "P" : o >= 41 && o < 47 ? "S" : o >= 47 && o < 52 ? "T" : null);

const WideCaption: React.FC<{ t: number }> = ({ t }) => {
  const c = CAPS.find((k) => t >= k.s && t < k.e);
  if (!c) return null;
  const total = c.words.reduce((a, w) => a + w.length + 1, 0);
  let acc = 0;
  const op = Math.min(1, (t - c.s) / 0.1);
  return (
    <div style={{ position: "absolute", left: 160, width: 1600, top: 940, textAlign: "center", fontFamily: SANS, fontWeight: 700, fontSize: 54, opacity: op }}>
      {c.words.map((w, i) => {
        const ws = c.s + (acc / total) * (c.e - c.s) * 0.92;
        acc += w.length + 1;
        const lc = letterColor(w);
        return (
          <span key={i} style={{ color: lc ?? (t >= ws ? "#FFFFFF" : "rgba(255,255,255,0.55)"), fontWeight: lc ? 900 : 700, textShadow: "0 2px 6px rgba(0,0,0,.95), 0 0 22px rgba(0,0,0,.9)" + (lc ? `, 0 0 20px ${lc}` : "") }}>
            {w}
            {i < c.words.length - 1 ? " " : ""}
          </span>
        );
      })}
    </div>
  );
};

/** 16:9: vertical film centred, live blurred backdrop, brand + chapter panels, wide captions */
export const Wide85: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / 30;
  const o = toOrig(t);
  const cat = chapter(o);
  const outro = o >= 73.4;
  const W = 1080 * (1080 / 1920); // 607.5
  return (
    <AbsoluteFill style={{ background: "#050507" }}>
      <AbsoluteFill style={{ overflow: "hidden" }}>
        <OffthreadVideo src={SRC} muted style={{ position: "absolute", left: 0, top: -1166, width: 1920, height: 3413, filter: "blur(46px) brightness(0.32) saturate(1.3)" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 60% 80% at 50% 50%, transparent 30%, rgba(0,0,0,.55) 100%)" }} />
      {/* left: brand */}
      <div style={{ position: "absolute", left: 0, width: 656, top: 0, height: 1080, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 26, opacity: outro ? 0.25 : 1 }}>
        <Img src={staticFile("brand/logo_brain.png")} style={{ height: 150, filter: "drop-shadow(0 0 30px rgba(193,1,17,.7))" }} />
        <Img src={staticFile("brand/logo_word.png")} style={{ height: 58 }} />
        <div style={{ width: 260, height: 3, background: "linear-gradient(90deg, transparent, #C10111, transparent)" }} />
        <div style={{ fontFamily: MONO, fontSize: 22, letterSpacing: "0.45em", color: "rgba(255,255,255,.6)" }}>SMS SUFFIX DECODED</div>
      </div>
      {/* right: chapter / legend */}
      <div style={{ position: "absolute", left: 1264, width: 656, top: 0, height: 1080, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 22, opacity: outro ? 0.25 : 1 }}>
        {cat ? (
          <>
            <div style={{ fontFamily: MONO, fontSize: 24, letterSpacing: "0.45em", color: COL[cat] }}>CATEGORY 0{"GPST".indexOf(cat) + 1}</div>
            <div style={{ width: 210, height: 210, borderRadius: 48, display: "flex", alignItems: "center", justifyContent: "center", background: `linear-gradient(150deg, ${COL[cat]}66, #0E1220 75%)`, border: `2px solid ${COL[cat]}AA`, boxShadow: `0 0 70px ${COL[cat]}88` }}>
              <span style={{ fontFamily: DISPLAY, fontWeight: 900, fontSize: 150, color: "white", textShadow: `0 0 30px ${COL[cat]}` }}>{cat}</span>
            </div>
            <div style={{ fontFamily: DISPLAY, fontWeight: 900, fontSize: 52, letterSpacing: "0.04em", color: "white" }}>{WORD[cat]}</div>
          </>
        ) : (
          (["G", "P", "S", "T"] as Cat[]).map((c) => (
            <div key={c} style={{ display: "flex", alignItems: "center", gap: 22, width: 400 }}>
              <div style={{ width: 70, height: 70, borderRadius: 18, display: "flex", alignItems: "center", justifyContent: "center", background: `${COL[c]}33`, border: `2px solid ${COL[c]}99` }}>
                <span style={{ fontFamily: DISPLAY, fontWeight: 900, fontSize: 44, color: "white" }}>{c}</span>
              </div>
              <span style={{ fontFamily: DISPLAY, fontWeight: 800, fontSize: 30, color: "rgba(255,255,255,.85)", letterSpacing: "0.05em" }}>{WORD[c]}</span>
            </div>
          ))
        )}
      </div>
      {/* centre film */}
      <div style={{ position: "absolute", left: (1920 - W) / 2, top: 0, width: W, height: 1080, boxShadow: "0 0 80px rgba(0,0,0,.8), 0 0 0 1px rgba(255,255,255,.08)" }}>
        <OffthreadVideo src={SRC} muted style={{ width: W, height: 1080 }} />
      </div>
      <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(0,0,0,.75) 0%, rgba(0,0,0,.5) 12%, transparent 24%)" }} />
      <WideCaption t={t} />
    </AbsoluteFill>
  );
};
