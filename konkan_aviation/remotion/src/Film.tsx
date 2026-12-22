import React from 'react';
import {AbsoluteFill, Audio, OffthreadVideo, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import captions from './captions.json';

type Cap = {from: number; to: number; text: string};

/** Narration captions, timed to the supplied audio. */
const Captions: React.FC = () => {
  const {fps} = useVideoConfig();
  const t = (useCurrentFrame() + 0.5) / fps;
  const c = (captions as Cap[]).find((x) => t >= x.from && t < x.to);
  if (!c) return null;
  return (
    <div style={{position: 'absolute', left: 60, right: 60, bottom: 485, textAlign: 'center', whiteSpace: 'pre-line',
      fontFamily: 'Arial, "Liberation Sans", Helvetica, sans-serif', fontSize: 82, lineHeight: '96px', color: '#fff',
      WebkitTextStroke: '7px rgba(12,16,22,0.88)', paintOrder: 'stroke fill', textShadow: '0 3px 14px rgba(0,0,0,0.35)'}}>
      {c.text}
    </div>
  );
};

export const Film: React.FC = () => {
  const f = useCurrentFrame();
  // opening exposure flash, as in the reference
  const flash = interpolate(f, [0, 2, 7], [0.82, 0.55, 0], {extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      <OffthreadVideo src={staticFile('film.mp4')} muted style={{width: '100%', height: '100%'}} />
      <AbsoluteFill style={{backgroundColor: '#eef1ee', opacity: flash}} />
      <Captions />
      <Audio src={staticFile('narration.m4a')} />
    </AbsoluteFill>
  );
};
