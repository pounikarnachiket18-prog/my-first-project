import React from 'react';
import {AbsoluteFill, Audio, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import edl from './edl.json';

/** Fade up from black at the very start; the cut to black lands on frame 2088, with the last low hit. */
export const BLACK = 2088;

export const Film: React.FC = () => {
  const f = useCurrentFrame();
  const veil = f >= BLACK ? 1 : interpolate(f, [0, 9], [1, 0], {extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      {edl.map((s) => (
        <Sequence key={s.name} name={s.name} from={s.from} durationInFrames={s.to - s.from}>
          <OffthreadVideo src={staticFile(`clips/${s.name}.mp4`)} muted style={{width: '100%', height: '100%'}} />
        </Sequence>
      ))}
      <AbsoluteFill style={{backgroundColor: '#000', opacity: veil}} />
      <Audio src={staticFile('sound.wav')} />
    </AbsoluteFill>
  );
};
