import React from 'react';
import {AbsoluteFill, Audio, Easing, Img, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import film from './film.json';
import {MOVES} from './moves';

const FONTS = `@font-face{font-family:HindM;src:url(${staticFile('fonts/Hind-Medium.ttf')})}`;
type Shot = {id: string; start: number; frames: number};
const Panel: React.FC<{s: Shot}> = ({s}) => {
  const f = useCurrentFrame(), m = MOVES[s.id], p = interpolate(f, [0, s.frames], [0, 1], {easing: Easing.inOut(Easing.sin), extrapolateRight: 'clamp'});
  const z = m.z[0] + (m.z[1] - m.z[0]) * p, x = (m.x?.[0] ?? 0) + ((m.x?.[1] ?? 0) - (m.x?.[0] ?? 0)) * p, y = (m.y?.[0] ?? 0) + ((m.y?.[1] ?? 0) - (m.y?.[0] ?? 0)) * p;
  const st: React.CSSProperties = {position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${z}) translate(${x}%, ${y}%)`};
  return <AbsoluteFill style={{background: '#000'}}>
    <Img src={staticFile(`board/${s.id}.jpg`)} style={st} />
    {m.bubble ? <Img src={staticFile(`board/${s.id}b.jpg`)} style={{...st, opacity: interpolate(f, [m.bubble, m.bubble + 9], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}} /> : null}
    <div style={{position: 'absolute', top: 60, left: 48, font: '30px HindM', color: '#fff', background: 'rgba(12,10,9,.72)', padding: '8px 18px', borderRadius: 6}}>ANIMATIC · {s.id} · {m.note}</div>
  </AbsoluteFill>;
};

export const Animatic: React.FC = () => {
  return <AbsoluteFill><style>{FONTS}</style>
    {film.shots.map((s) => <Sequence key={s.id} from={s.start} durationInFrames={s.frames}><Panel s={s} /></Sequence>)}
    <Audio src={staticFile('audio/animatic.wav')} />
  </AbsoluteFill>;
};
