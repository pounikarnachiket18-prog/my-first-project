// 40 s cut — final beat: the train departs and the channel name lands.
import React, { useEffect, useState } from "react";
import { AbsoluteFill, OffthreadVideo, interpolate, staticFile, useCurrentFrame, useDelayRender } from "remotion";
import { loadLocalFonts, HI, IN, OS } from "./fonts";
import { W, smooth } from "./timeline";

const BRAND = "#C0010F"; // JUST KNOW IT red
export const OUTRO_LEN = 100;

export const ChannelOutro: React.FC = () => {
  const f = useCurrentFrame();
  const { delayRender, continueRender } = useDelayRender();
  const [handle] = useState(() => delayRender("fonts"));
  useEffect(() => {
    loadLocalFonts().then(() => continueRender(handle));
  }, [continueRender, handle]);
  const dark = smooth((f - 4) / 18);
  const streak = interpolate(f, [12, 34], [-0.3, 1.3], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const name = smooth((f - 18) / 14);
  const tag = smooth((f - 34) / 12);
  const cta = smooth((f - 48) / 12);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <OffthreadVideo src={staticFile("railbuffer/gen/outro_bg.mp4")} muted />
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 52%, rgba(10,4,4,${0.55 * dark}) 0%, rgba(5,2,2,${0.88 * dark}) 75%)` }} />
      {/* red light streak */}
      <div
        style={{
          position: "absolute",
          top: 905,
          left: `${streak * 100 - 30}%`,
          width: "60%",
          height: 6,
          background: `linear-gradient(90deg, transparent, ${BRAND}, #ff6a5a, ${BRAND}, transparent)`,
          boxShadow: `0 0 40px 8px ${BRAND}`,
          opacity: f < 40 ? 1 : interpolate(f, [40, 52], [1, 0], { extrapolateRight: "clamp" }),
        }}
      />
      <div style={{ position: "absolute", top: 760, width: W, textAlign: "center" }}>
        <div
          style={{
            fontFamily: OS,
            fontWeight: 600,
            fontSize: 124,
            letterSpacing: 8 + 16 * (1 - name),
            whiteSpace: "nowrap",
            color: "#fff",
            opacity: name,
            transform: `scale(${1.08 - 0.08 * name})`,
            textShadow: `0 0 30px rgba(192,1,15,${0.6 * name})`,
          }}
        >
          JUST KNOW <span style={{ color: BRAND, textShadow: `0 0 24px ${BRAND}` }}>IT</span>
        </div>
        <div style={{ width: 220 * tag, height: 6, background: BRAND, margin: "18px auto 26px" }} />
        <div style={{ fontFamily: IN, fontWeight: 400, fontSize: 44, color: "rgba(255,255,255,0.9)", opacity: tag, letterSpacing: 1 }}>Curiosity starts here.</div>
        <div style={{ marginTop: 60, opacity: cta, transform: `translateY(${(1 - cta) * 16}px)` }}>
          <span style={{ display: "inline-block", border: `3px solid ${BRAND}`, color: "#fff", fontFamily: OS, fontWeight: 600, fontSize: 40, letterSpacing: 6, padding: "10px 34px", borderRadius: 4 }}>
            FOLLOW FOR MORE
          </span>
          <div style={{ fontFamily: HI, fontWeight: 700, fontSize: 38, color: "rgba(255,255,255,0.85)", marginTop: 18 }}>ऐसी और जानकारी के लिए फॉलो करें</div>
        </div>
      </div>
      <div style={{ position: "absolute", bottom: 60, width: W, textAlign: "center", fontFamily: IN, fontSize: 22, color: "rgba(255,255,255,0.7)" }}>
        Independent fan-made educational animation · Not an official Indian Railways production
      </div>
    </AbsoluteFill>
  );
};
