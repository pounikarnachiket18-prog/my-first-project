import React from "react";
import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from "remotion";
import {FONT, SERIF} from "../fonts";

// 9.8 — black to gold; the closing line, then the film's title
export const EndTitle: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const gold = interpolate(t, [0, 3], [0, 1], {extrapolateRight: "clamp"});
  const l1 = interpolate(t, [0.4, 1.2], [0, 1], {extrapolateLeft: "clamp", extrapolateRight: "clamp"});
  const l2 = interpolate(t, [2.4, 3.2], [0, 1], {extrapolateLeft: "clamp", extrapolateRight: "clamp"});
  return (
    <AbsoluteFill style={{background: "#000", justifyContent: "center", alignItems: "center"}}>
      <AbsoluteFill style={{opacity: gold, background: "radial-gradient(ellipse 90% 60% at 50% 70%, #7a4e12 0%, #2a1704 55%, #000 100%)"}} />
      <div style={{position: "absolute", top: 640, width: 880, textAlign: "center", opacity: l1,
        transform: `translateY(${(1 - l1) * 20}px)`, fontFamily: SERIF, fontWeight: 400, fontSize: 60, lineHeight: 1.6, color: "#f6ead2"}}>
        कुछ रिश्ते खून से नहीं…<br />निभाए गए वादों से बनते हैं।
      </div>
      <div style={{position: "absolute", top: 1080, width: 900, textAlign: "center", opacity: l2, color: "#FFD21F"}}>
        <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 96, lineHeight: 1.1, textShadow: "0 4px 24px rgba(0,0,0,0.6)"}}>महाराष्ट्र एक्सप्रेस</div>
        <div style={{fontFamily: FONT, fontWeight: 700, fontSize: 56, marginTop: 18, color: "#f6ead2"}}>पत्थर 418 — चार दोस्तों का वादा</div>
      </div>
    </AbsoluteFill>
  );
};
