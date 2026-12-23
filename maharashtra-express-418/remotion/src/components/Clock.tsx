import React from "react";
import {AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import manifest from "../data/manifest.json";
import {Move} from "../data/shots";
import {Picture} from "./ShotView";

const M = manifest as unknown as {stills: Record<string, string>; clockLayers: boolean; clockPivot?: [number, number]};

const secs = (t: string) => {
  const [h, m, s] = t.split(":").map(Number);
  return h * 3600 + m * 60 + s;
};

// Station clock from the layer renders: the dial and each hand (rendered at 12 o'clock on transparent film)
// rotated about the clock centre. Until the layers exist, the full test frame stands in.
export const Clock: React.FC<{times: [string, string]; p: number; move?: Move; filter?: string}> = ({times, p, move, filter}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (!M.clockLayers || !M.clockPivot) return <Picture src={M.stills.clock} move={move} p={p} filter={filter} />;
  const [a, b] = times.map(secs);
  const span = b - a;
  // a real-time span ticks once a second; a time-lapse (2.4) sweeps smoothly
  const t = span <= 5 ? Math.min(b, a + Math.floor(frame / fps)) : a + span * Math.min(1, p * 1.05);
  const sec = t % 60, min = (t / 60) % 60, hr = (t / 3600) % 12;
  const [cx, cy] = M.clockPivot;
  const s = 1.04 + 0.08 * p;
  const layer = (name: string, deg: number) => (
    <Img src={staticFile(`r/stills/final/clock_${name}.png`)}
      style={{position: "absolute", width: "100%", height: "100%", transformOrigin: `${cx * 100}% ${cy * 100}%`, transform: `rotate(${deg}deg)`}} />
  );
  return (
    <AbsoluteFill style={{transform: `scale(${s})`, transformOrigin: `${cx * 100}% ${cy * 100}%`, filter}}>
      {layer("dial", 0)}
      {layer("hour", hr * 30)}
      {layer("minute", min * 6)}
      {layer("second", (span <= 5 ? Math.floor(sec) : sec) * 6)}
    </AbsoluteFill>
  );
};
