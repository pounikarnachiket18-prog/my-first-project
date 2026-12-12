// Thumbnail / cover for the 1:20 JCB reel, in the mindset-mode look: heavy lowercase Poppins, red box,
// hand-drawn circle, pixel icons, light/dark cards. 9:16 for YouTube Shorts, 1:1 for the feed.
import React from "react";
import { AbsoluteFill, Img, staticFile, useVideoConfig } from "remotion";
import { K, Pixel, usePoppins } from "./KineticJcb";

const Loop: React.FC<{ w: number; h: number; sw?: number }> = ({ w, h, sw = 9 }) => {
  const X = (v: number) => (v / 100) * w;
  const Y = (v: number) => (v / 50) * h;
  const d = `M${X(58)},${Y(6)} C${X(88)},${Y(4)} ${X(99)},${Y(16)} ${X(97)},${Y(27)} C${X(95)},${Y(40)} ${X(72)},${Y(47)} ${X(48)},${Y(46)} C${X(22)},${Y(45)} ${X(3)},${Y(37)} ${X(3)},${Y(25)} C${X(3)},${Y(12)} ${X(24)},${Y(4)} ${X(50)},${Y(5)} C${X(60)},${Y(5)} ${X(70)},${Y(7)} ${X(76)},${Y(10)}`;
  return (
    <svg width={w} height={h} style={{ position: "absolute", overflow: "visible", filter: "drop-shadow(0 3px 4px rgba(0,0,0,0.5))" }}>
      <path d={d} fill="none" stroke={K.red} strokeWidth={sw} strokeLinecap="round" />
    </svg>
  );
};

const Box: React.FC<{ children: React.ReactNode; rot?: number }> = ({ children, rot = -2 }) => (
  <span style={{ position: "relative", display: "inline-block", color: "#fff", padding: "0 0.14em" }}>
    <span style={{ position: "absolute", inset: "0.1em -0.02em -0.02em", background: K.red, borderRadius: 8, transform: `rotate(${rot}deg)`, boxShadow: "0 10px 0 #8E0F04" }} />
    <span style={{ position: "relative" }}>{children}</span>
  </span>
);

export const ThumbV7: React.FC = () => {
  usePoppins();
  const { width: W, height: H } = useVideoConfig();
  const tall = H > W;
  const hero = staticFile("jcb5/frames/f_02700.jpg");
  const cab = staticFile("jcb5/frames/f_02050.jpg");
  if (tall) {
    const heroT = staticFile("jcb5/frames/f_02620.jpg");
    return (
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 30%, #F4F4F6 0%, #E3E4E8 55%, #CFD0D6 100%)", fontFamily: K.font }}>
        {/* hero image, lower two thirds */}
        <div style={{ position: "absolute", left: 0, right: 0, top: 640, height: 1280, overflow: "hidden" }}>
          <Img src={heroT} style={{ position: "absolute", height: 1280, left: -150, top: 0 }} />
          <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, #E3E4E8 0%, rgba(227,228,232,0) 18%)" }} />
        </div>
        {/* cab inset with circled lever */}
        <div style={{ position: "absolute", left: 600, top: 1300, width: 430, height: 430, borderRadius: 34, overflow: "hidden", border: "10px solid #fff", boxShadow: "0 22px 50px rgba(0,0,0,0.45)", transform: "rotate(3deg)" }}>
          <Img src={cab} style={{ width: 430, height: 430 }} />
          <div style={{ position: "absolute", left: 22, top: 180, width: 150, height: 210 }}>
            <Loop w={150} h={210} sw={8} />
          </div>
        </div>
        <div style={{ position: "absolute", left: 560, top: 1760, width: 500, textAlign: "center", transform: "rotate(3deg)" }}>
          <span style={{ background: K.ink, color: "#fff", fontWeight: 800, fontSize: 44, padding: "10px 26px 4px", borderRadius: 12, whiteSpace: "nowrap" }}>har lever ka kaam</span>
        </div>
        {/* headline */}
        <div style={{ position: "absolute", top: 150, left: 0, right: 0, textAlign: "center", fontWeight: 800, color: K.ink, letterSpacing: "-0.02em", lineHeight: 1.08 }}>
          <div style={{ fontSize: 150 }}><Box>excavator</Box></div>
          <div style={{ fontSize: 112, marginTop: 26 }}>kaise chalate</div>
          <div style={{ fontSize: 112 }}>hain?</div>
        </div>
        <div style={{ position: "absolute", left: 70, top: 1350, transform: "rotate(-4deg)" }}>
          <span style={{ background: "#fff", color: K.ink, fontWeight: 800, fontSize: 52, padding: "12px 30px 6px", borderRadius: 16, boxShadow: "0 10px 0 rgba(0,0,0,0.25)" }}>
            sirf <span style={{ color: K.red }}>80 sec</span> mein
          </span>
        </div>
        <Pixel name="joystick" px={11} x={140} y={90} bob={0} />
        <Pixel name="excavator" px={9} x={950} y={88} bob={0} />
        <div style={{ position: "absolute", left: 0, right: 0, top: 48, display: "flex", justifyContent: "center", alignItems: "center", gap: 14 }}>
          <div style={{ width: 62, height: 62, borderRadius: 99, background: K.redDeep, display: "flex", alignItems: "center", justifyContent: "center" }}>
            <Img src={staticFile("jcb/k/justknowit-brain.png")} style={{ height: 40 }} />
          </div>
          <Img src={staticFile("jcb/k/justknowit-text.png")} style={{ height: 34, filter: "brightness(0)" }} />
        </div>
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill style={{ background: "#141418", fontFamily: K.font }}>
      <Img src={hero} style={{ position: "absolute", width: W, height: W }} />
      <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(10,10,12,0.72) 0%, rgba(10,10,12,0.15) 45%, rgba(10,10,12,0) 70%)" }} />
      <div style={{ position: "absolute", top: 70, left: 0, right: 0, textAlign: "center", fontWeight: 800, color: "#fff", letterSpacing: "-0.02em", lineHeight: 1.08, textShadow: "0 6px 20px rgba(0,0,0,0.5)" }}>
        <div style={{ fontSize: 122 }}><Box>excavator</Box></div>
        <div style={{ fontSize: 92, marginTop: 18 }}>kaise chalate hain?</div>
      </div>
      <div style={{ position: "absolute", left: 640, top: 660, width: 380, height: 380, borderRadius: 30, overflow: "hidden", border: "9px solid #fff", boxShadow: "0 20px 44px rgba(0,0,0,0.5)", transform: "rotate(3deg)" }}>
        <Img src={cab} style={{ width: 380, height: 380 }} />
        <div style={{ position: "absolute", left: 18, top: 158, width: 134, height: 188 }}>
          <Loop w={134} h={188} sw={7} />
        </div>
      </div>
      <div style={{ position: "absolute", left: 60, top: 905, transform: "rotate(-4deg)" }}>
        <span style={{ background: "#fff", color: K.ink, fontWeight: 800, fontSize: 50, padding: "12px 28px 6px", borderRadius: 16, boxShadow: "0 10px 0 rgba(0,0,0,0.3)" }}>
          sirf <span style={{ color: K.red }}>80 sec</span> mein
        </span>
      </div>
    </AbsoluteFill>
  );
};
