import React from "react";
import {AbsoluteFill, Img, interpolate, Easing, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import manifest from "../data/manifest.json";
import {Move, Shot} from "../data/shots";
import {Clock} from "./Clock";
import {EndTitle} from "./EndTitle";

const M = manifest as unknown as {stills: Record<string, string>; seq: Record<string, string[]>};

const ease = Easing.bezier(0.33, 0, 0.67, 1);

// scale, x%, y% at progress p for each camera move
const moveAt = (move: Move | undefined, p: number) => {
  const e = ease(p);
  const lerp = (a: number, b: number) => a + (b - a) * e;
  switch (move) {
    case "push": return {s: lerp(1.04, 1.13), x: 0, y: 0};
    case "pull": return {s: lerp(1.13, 1.04), x: 0, y: 0};
    case "driftL": return {s: 1.1, x: lerp(3, -3), y: 0};
    case "driftR": return {s: 1.1, x: lerp(-3, 3), y: 0};
    case "down": return {s: 1.1, x: 0, y: lerp(3, -3)};
    case "up": return {s: 1.1, x: 0, y: lerp(-3, 3)};
    default: return {s: lerp(1.04, 1.07), x: 0, y: 0};
  }
};

const FILTERS: Record<string, string> = {
  night: "saturate(0.88) contrast(1.06)",
  cool: "saturate(0.9) hue-rotate(-4deg) contrast(1.04)",
  warm: "sepia(0.1) saturate(1.08) contrast(1.04)",
  flashback: "saturate(0.22) contrast(1.18) brightness(0.92)",
};

export const Picture: React.FC<{src: string; move?: Move; p: number; filter?: string}> = ({src, move, p, filter}) => {
  const m = moveAt(move, p);
  return (
    <Img
      src={staticFile(src)}
      style={{
        position: "absolute", width: "100%", height: "100%", objectFit: "cover",
        transform: `translate(${m.x}%, ${m.y}%) scale(${m.s})`, filter,
      }}
    />
  );
};

// animated train shots: 24 fps renders (some every 2nd frame), slowed at most to 80 % to fill the cut
const SeqPicture: React.FC<{files: string[]; dur: number; filter?: string}> = ({files, dur, filter}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const nums = files.map((f) => parseInt(f.split("/").pop()!, 10));
  const last = nums[nums.length - 1];
  const avail = last / 24;
  const rate = Math.max(0.8, Math.min(1, avail / dur));
  const want = 1 + Math.floor((frame / fps) * rate * 24);
  let i = 0;
  while (i + 1 < nums.length && nums[i + 1] <= want) i++;
  return <Img src={staticFile(files[i])} style={{position: "absolute", width: "100%", height: "100%", objectFit: "cover", filter}} />;
};

export const ShotView: React.FC<{shot: Shot}> = ({shot}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dur = shot.to - shot.from;
  const n = dur * fps;
  const p = Math.min(1, frame / n);
  const filter = (shot.fx || []).map((f) => FILTERS[f]).filter(Boolean).join(" ") || undefined;
  const fi = (shot.fadeIn || 0) * fps, fo = (shot.fadeOut || 0) * fps;
  const opacity = Math.min(
    fi ? interpolate(frame, [0, fi], [0, 1], {extrapolateRight: "clamp"}) : 1,
    fo ? interpolate(frame, [n - fo, n], [1, 0], {extrapolateLeft: "clamp"}) : 1,
  );
  let body: React.ReactNode = null;
  if (shot.kind === "still" && shot.src) {
    const a = M.stills[shot.src];
    const b = shot.src2 ? M.stills[shot.src2] : undefined;
    const mix = b ? interpolate(p, [0.45, 0.6], [0, 1], {extrapolateLeft: "clamp", extrapolateRight: "clamp"}) : 0;
    body = (
      <>
        {a ? <Picture src={a} move={shot.move} p={p} filter={filter} /> : null}
        {b ? <AbsoluteFill style={{opacity: mix}}><Picture src={b} move={shot.move} p={p} filter={filter} /></AbsoluteFill> : null}
      </>
    );
  } else if (shot.kind === "seq" && shot.src && M.seq[shot.src]?.length) {
    body = <SeqPicture files={M.seq[shot.src]} dur={dur} filter={filter} />;
  } else if (shot.kind === "clock") {
    body = <Clock times={shot.clock!} p={p} move={shot.move} filter={filter} />;
  } else if (shot.kind === "title") {
    body = <EndTitle />;
  }
  return <AbsoluteFill style={{backgroundColor: "#000", opacity, overflow: "hidden"}}>{body}</AbsoluteFill>;
};
