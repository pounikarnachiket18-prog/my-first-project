import React from 'react';
import {AbsoluteFill, Audio, Img, interpolate, staticFile, useCurrentFrame} from 'remotion';
import timeline from './timeline.json';

type Shot = {id: string; from: number; to: number; fade: number};
const shots = timeline as Shot[];
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

/** Rendered frames. A shot runs `fade` frames past its end, under the start of the next one, for the dissolve. */
const Pictures: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <>
      {shots.map((s, i) => {
        if (f < s.from || f >= s.to + s.fade) return null;
        const prev = shots[i - 1]?.fade ?? 0;
        const opacity = prev ? interpolate(f, [s.from, s.from + prev], [1 / (prev + 1), 1], clamp) : 1;
        return <Img key={s.id} maxRetries={8} delayRenderTimeoutInMilliseconds={110000} src={staticFile(`frames/${s.id}/${String(f - s.from).padStart(4, '0')}.jpg`)} style={{position: 'absolute', inset: 0, width: 1080, height: 1920, opacity}} />;
      })}
    </>
  );
};

export const Film: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Pictures />
      {f >= 2600 && <AbsoluteFill style={{background: '#000'}} />}
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
