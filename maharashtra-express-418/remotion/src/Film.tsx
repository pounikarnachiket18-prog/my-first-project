import React from "react";
import {AbsoluteFill, Sequence, staticFile, interpolate, useVideoConfig} from "remotion";
import {Audio} from "@remotion/media";
import "./fonts";
import {SCHEDULE, SFX_TIMED, TIMELINE} from "./data/timing";
import {ShotView} from "./components/ShotView";
import {Captions, Subtitles} from "./components/Captions";
import {Fog, Grain, Rain} from "./components/Overlays";

export const Film: React.FC = () => {
  const {fps} = useVideoConfig();
  const f = (s: number) => Math.round(s * fps);
  return (
    <AbsoluteFill style={{backgroundColor: "#000"}}>
      {TIMELINE.map((s) => (
        <Sequence key={s.id} name={`shot ${s.id}`} from={f(s.from)} durationInFrames={f(s.to) - f(s.from)}>
          <ShotView shot={s} />
          {s.fx?.includes("fog") ? <Fog /> : null}
          {s.fx?.includes("rain") ? <Rain seed={s.id} amount={s.id.startsWith("7") ? 70 : 110} /> : null}
        </Sequence>
      ))}
      <Grain />
      <Captions />
      <Subtitles />
      {SCHEDULE.filter((b) => b.file).map((b) => (
        <Sequence key={b.id} name={`voice ${b.id}`} from={f(b.start)} durationInFrames={f(b.dur) + 2}>
          <Audio src={staticFile(b.file!)} />
        </Sequence>
      ))}
      {SFX_TIMED.map((s, i) => (
        <Sequence key={i} name={`sfx ${s.file}`} from={f(s.at)} durationInFrames={s.dur ? f(s.dur) : undefined}>
          <Audio src={staticFile(`sfx/${s.file}`)}
            volume={(fr) => s.vol * (s.fade && s.dur ? interpolate(fr, [0, f(s.fade), f(s.dur - s.fade), f(s.dur)], [0, 1, 1, 0],
              {extrapolateLeft: "clamp", extrapolateRight: "clamp"}) : 1)} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
