import React from "react";
import {AbsoluteFill, random, useCurrentFrame, useVideoConfig} from "remotion";

// falling rain streaks, deterministic per seed
export const Rain: React.FC<{seed?: string; amount?: number}> = ({seed = "rain", amount = 110}) => {
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();
  return (
    <AbsoluteFill style={{pointerEvents: "none"}}>
      {Array.from({length: amount}).map((_, i) => {
        const x = random(`${seed}x${i}`) * width;
        const speed = 55 + random(`${seed}s${i}`) * 45;
        const len = 60 + random(`${seed}l${i}`) * 110;
        const y = ((random(`${seed}y${i}`) * (height + len) + frame * speed) % (height + len)) - len;
        const o = 0.08 + random(`${seed}o${i}`) * 0.18;
        return <div key={i} style={{position: "absolute", left: x, top: y, width: 2, height: len, opacity: o,
          background: "linear-gradient(to bottom, rgba(255,255,255,0), rgba(225,235,245,0.9))", transform: "rotate(7deg)"}} />;
      })}
    </AbsoluteFill>
  );
};

// slow drifting mist veil
export const Fog: React.FC = () => {
  const frame = useCurrentFrame();
  const x = Math.sin(frame / 90) * 6;
  return <AbsoluteFill style={{pointerEvents: "none", opacity: 0.22,
    background: `radial-gradient(ellipse 80% 40% at ${50 + x}% 62%, rgba(210,215,222,0.9), rgba(210,215,222,0) 70%)`}} />;
};

// film grain (fresh pattern each frame) + vignette
export const Grain: React.FC<{strength?: number}> = ({strength = 0.07}) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{pointerEvents: "none"}}>
      <svg width="100%" height="100%" style={{position: "absolute", opacity: strength, mixBlendMode: "overlay"}}>
        <filter id={`g${frame % 12}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={frame % 12} stitchTiles="stitch" />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#g${frame % 12})`} />
      </svg>
      <AbsoluteFill style={{background: "radial-gradient(ellipse 75% 65% at 50% 48%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)"}} />
    </AbsoluteFill>
  );
};
