import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { H, W, smooth } from "./timeline";
import { FR, HI, IN, OS } from "./fonts";
import { StoryWorld, X, crashModel, outroFrame, splitFrame, storyFrame } from "./story";

const RED = "#d4161c";
const DPR = Number(process.env.REMOTION_RB_DPR ?? 1);
const clampO = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// ---------------- 3D layers ----------------
/** X1–X5 full frame; F = absolute frame */
export const StoryCanvas: React.FC = () => {
  const F = useCurrentFrame() + X.x1;
  const st = storyFrame(F);
  const freeze = smooth((F - (X.x5 - 20)) / 4) * (F < X.x5 ? 1 : 0);
  return (
    <AbsoluteFill style={{ filter: freeze > 0 ? `grayscale(${0.85 * freeze}) contrast(${1 + 0.15 * freeze})` : undefined }}>
      <ThreeCanvas width={W} height={H} dpr={DPR} shadows gl={{ antialias: true, preserveDrawingBuffer: true }} camera={{ fov: 45 }}>
        <StoryWorld E={st.E} buffers={st.buffers} cam={st.cam} bufScale={st.bufScale} ghost={st.ghost} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

export const SplitCanvas: React.FC = () => {
  const F = useCurrentFrame() + X.x6;
  const { E, cam } = splitFrame(F);
  const half = (buffers: boolean) => (
    <ThreeCanvas width={W} height={H / 2} dpr={DPR} shadows gl={{ antialias: true, preserveDrawingBuffer: true }} camera={{ fov: 40 }}>
      <StoryWorld E={E} buffers={buffers} cam={cam} />
    </ThreeCanvas>
  );
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", top: 0, left: 0, width: W, height: H / 2, overflow: "hidden" }}>{half(false)}</div>
      <div style={{ position: "absolute", top: H / 2, left: 0, width: W, height: H / 2, overflow: "hidden" }}>{half(true)}</div>
    </AbsoluteFill>
  );
};

export const OutroCanvas: React.FC = () => {
  const F = useCurrentFrame() + X.x7;
  const o = outroFrame(F);
  return (
    <ThreeCanvas width={W} height={H} dpr={DPR} shadows gl={{ antialias: true, preserveDrawingBuffer: true }} camera={{ fov: 45 }}>
      <StoryWorld E={-10} buffers cam={o.cam} sOverride={o.s} />
    </ThreeCanvas>
  );
};

// ---------------- 2D overlays ----------------
const Headline: React.FC<{ hi: string; en: string; o: number; top?: number; color?: string }> = ({ hi, en, o, top = 330, color = RED }) => (
  <div style={{ position: "absolute", top, width: W, textAlign: "center", opacity: o, transform: `scale(${0.9 + 0.1 * o})` }}>
    <div style={{ fontFamily: HI, fontWeight: 800, fontSize: 84, color: "#fff", textShadow: "0 4px 18px rgba(0,0,0,0.85)", lineHeight: 1.15 }}>{hi}</div>
    <div style={{ fontFamily: FR, fontStyle: "italic", fontWeight: 700, fontSize: 64, color, WebkitTextStroke: "2px #fff", textShadow: "0 5px 18px rgba(0,0,0,0.6)", marginTop: 8 }}>{en}</div>
  </div>
);

/** X1 question card + X4 freeze label + impact flashes */
export const StoryOverlay: React.FC = () => {
  const F = useCurrentFrame() + X.x1;
  const q = Math.min(smooth((F - (X.x1 + 18)) / 12), smooth((X.x2 + 8 - F) / 10));
  const freeze = F >= X.x5 - 20 && F < X.x5 ? smooth((F - (X.x5 - 20)) / 5) : 0;
  // red flash on each impact in X2 (real time) and X3 (slow motion)
  let flash = 0;
  if (F >= X.x2 && F < X.x5) {
    const { E } = storyFrame(F);
    for (const at of crashModel(0, false).impacts.map((i) => i.at)) {
      const d = E - at;
      if (d >= 0) flash = Math.max(flash, Math.exp(-d / (F >= X.x3 && F < X.x4 ? 1.2 : 3)));
    }
  }
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, rgba(255,60,20,0) 30%, rgba(200,20,10,0.55) 100%)", opacity: flash * 0.9 }} />
      <Headline hi="बफर न हों तो?" en="What if there were no buffers?" o={q} />
      {freeze > 0 && (
        <>
          <div style={{ position: "absolute", top: 300, width: W, textAlign: "center", opacity: freeze }}>
            <div style={{ display: "inline-block", background: RED, color: "#fff", fontFamily: OS, fontWeight: 600, fontSize: 54, letterSpacing: 6, padding: "10px 34px" }}>WITHOUT BUFFERS</div>
            <div style={{ fontFamily: HI, fontWeight: 800, fontSize: 64, color: "#fff", marginTop: 16, textShadow: "0 4px 16px rgba(0,0,0,0.9)" }}>डिब्बे एक-दूसरे पर चढ़ जाते!</div>
          </div>
        </>
      )}
    </AbsoluteFill>
  );
};

/** X5: tape-rewind look */
export const RewindOverlay: React.FC = () => {
  const lf = useCurrentFrame();
  const o = Math.min(smooth(lf / 4), smooth((60 - lf) / 6));
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <AbsoluteFill style={{ background: "repeating-linear-gradient(180deg, rgba(255,255,255,0.07) 0px, rgba(255,255,255,0.07) 2px, transparent 2px, transparent 6px)" }} />
      <div style={{ position: "absolute", top: 200 + ((lf * 37) % 1400), width: W, height: 26, background: "rgba(255,255,255,0.18)", filter: "blur(4px)" }} />
      <div style={{ position: "absolute", top: 300, width: W, textAlign: "center", fontFamily: OS, fontWeight: 600, fontSize: 96, color: "#fff", textShadow: "0 0 20px rgba(0,0,0,0.6)", letterSpacing: 4 }}>◀◀</div>
    </AbsoluteFill>
  );
};

/** X6 labels on the two halves */
export const SplitOverlay: React.FC = () => {
  const lf = useCurrentFrame();
  const o = smooth((lf - 4) / 10);
  const tag = (top: number, ok: boolean) => (
    <div style={{ position: "absolute", top, left: 0, width: W, display: "flex", justifyContent: "center", opacity: o }}>
      <div style={{ display: "flex", alignItems: "center", gap: 18, background: ok ? "rgba(20,110,60,0.92)" : "rgba(200,20,24,0.92)", padding: "10px 30px 12px", borderRadius: 6 }}>
        <span style={{ fontFamily: OS, fontWeight: 600, fontSize: 44, color: "#fff", letterSpacing: 4 }}>{ok ? "✓ WITH BUFFERS" : "✕ WITHOUT BUFFERS"}</span>
        <span style={{ fontFamily: HI, fontWeight: 700, fontSize: 36, color: "#fff" }}>{ok ? "बफर के साथ" : "बिना बफर"}</span>
      </div>
    </div>
  );
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", top: H / 2 - 4, left: 0, width: W, height: 8, background: "#111" }} />
      <div style={{ position: "absolute", top: H / 2 - 2, left: 0, width: W * o, height: 4, background: RED }} />
      {tag(200, false)}
      {tag(H / 2 + 50, true)}
    </AbsoluteFill>
  );
};

/** X7 end card */
export const EndCard: React.FC = () => {
  const F = useCurrentFrame() + X.x7;
  const e = outroFrame(F).ending;
  if (e <= 0) return null;
  return (
    <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(8,8,10,${0.2 * e}) 0%, rgba(8,8,10,${0.75 * e}) 60%, rgba(8,8,10,${0.85 * e}) 100%)` }}>
      <div style={{ position: "absolute", top: 1180, width: W, textAlign: "center", opacity: e, transform: `translateY(${(1 - e) * 30}px)` }}>
        <div style={{ fontFamily: OS, fontWeight: 600, fontSize: 96, letterSpacing: 12, color: "#fff" }}>SIDE BUFFER</div>
        <div style={{ width: 140, height: 6, background: RED, margin: "10px auto 22px" }} />
        <div style={{ fontFamily: HI, fontWeight: 800, fontSize: 70, color: "#fff" }}>छोटा पुर्ज़ा, बड़ा काम।</div>
        <div style={{ fontFamily: IN, fontWeight: 400, fontSize: 34, color: "rgba(255,255,255,0.8)", marginTop: 12 }}>Small part. Big job.</div>
      </div>
    </AbsoluteFill>
  );
};

/** quick white flash used between beats */
export const Flash: React.FC<{ len?: number; color?: string }> = ({ len = 18, color = "#fbf8f2" }) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, len * 0.4, len * 0.5, len], [0, 1, 1, 0], clampO);
  return <AbsoluteFill style={{ background: color, opacity: o }} />;
};
