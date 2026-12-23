import React from 'react';
import {AbsoluteFill, Audio, Easing, Img, OffthreadVideo, Sequence, continueRender, delayRender, interpolate, staticFile, useCurrentFrame} from 'remotion';

const FPS = 24;
// same table as blender/film.py (seconds on the film timeline)
const SHOTS: [string, number, number][] = [
  ['dock', 0, 14.7], ['hero', 14.7, 19.9], ['strike', 19.9, 23.4], ['breakup', 23.4, 26.4], ['reentry', 26.4, 29.2], ['fanout', 29.2, 32],
  ['marine', 32, 34.6], ['sealink', 34.6, 37.8], ['river', 37.8, 39.4], ['match', 39.4, 42], ['stadium', 42, 47], ['pune', 47, 50.4],
  ['zeromile', 50.4, 52.6], ['deeksha', 52.6, 54], ['delhi', 54, 57.8], ['plumes', 57.8, 61.2], ['deorbit', 61.2, 65.6], ['nemo', 65.6, 69.8], ['night', 69.8, 79],
];
const f = (s: number) => Math.round(s * FPS);
const ease = Easing.bezier(0.16, 1, 0.3, 1);
const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const h = delayRender('fonts');
Promise.all([['JK', 'InterDisplay-Bold.otf', '700'], ['JK', 'InterDisplay-Medium.otf', '500']].map(([n, u, w]) => new FontFace(n, `url(${staticFile(u)})`, {weight: w}).load().then((x) => document.fonts.add(x)))).then(() => continueRender(h));

const Place: React.FC<{name: string; sub: string; dur: number}> = ({name, sub, dur}) => {
  const t = useCurrentFrame();
  const a = interpolate(t, [2, 12], [0, 1], {...cl, easing: ease});
  const o = interpolate(t, [dur - 8, dur], [1, 0], cl);
  return (
    <AbsoluteFill style={{opacity: o}}>
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 700, background: 'linear-gradient(to top, rgba(0,0,0,.42), rgba(0,0,0,0))', opacity: a}} />
      <div style={{position: 'absolute', left: 84, right: 84, bottom: 432, fontFamily: 'JK', color: '#fff', textShadow: '0 2px 24px rgba(0,0,0,.55)'}}>
        <div style={{overflow: 'hidden', paddingBottom: 6}}>
          <div style={{fontWeight: 700, fontSize: 104, lineHeight: 1.02, letterSpacing: -2.5, transform: `translateY(${(1 - a) * 112}%)`}}>{name}</div>
        </div>
        <div style={{fontWeight: 500, fontSize: 38, marginTop: 8, opacity: interpolate(t, [9, 18], [0, 0.92], cl)}}>{sub}</div>
      </div>
    </AbsoluteFill>
  );
};
const PLACES: [string, string, number, number][] = [
  ['Mumbai', 'Marine Drive', 32.05, 34.55], ['Ahmedabad', 'Sabarmati Riverfront', 37.85, 39.38], ['Pune', 'Mumbai–Pune highway', 47.1, 50.0],
  ['Nagpur', 'Zero Mile', 50.45, 52.55], ['New Delhi', 'India Gate', 54.05, 57.2],
];
const Tag: React.FC<{dur: number}> = ({dur}) => {
  const t = useCurrentFrame();
  return <div style={{position: 'absolute', top: 212, left: 84, fontFamily: 'JK', fontWeight: 500, fontSize: 30, color: '#fff', opacity: 0.82 * interpolate(t, [0, 10, dur - 10, dur], [0, 1, 1, 0], cl), textShadow: '0 1px 12px rgba(0,0,0,.7)'}}>CGI simulation. This has not happened.</div>;
};
const EndCard: React.FC = () => {
  const t = useCurrentFrame();
  const a = interpolate(t, [0, 22], [0, 1], {...cl, easing: ease});
  return (
    <AbsoluteFill style={{alignItems: 'center'}}>
      <Img src={staticFile('logo.png')} style={{position: 'absolute', top: 560, width: 560, opacity: a, transform: `translateY(${(1 - a) * 26}px)`, filter: 'drop-shadow(0 4px 40px rgba(0,0,0,.6))'}} />
    </AbsoluteFill>
  );
};
/** the stadium dust fills the lens, then thins out over Pune */
const Dust: React.FC = () => {
  const t = useCurrentFrame();
  return <AbsoluteFill style={{background: 'radial-gradient(120% 90% at 60% 55%, #cbb799, #a8947a 60%, #8d7b66)', opacity: interpolate(t, [0, 13, 17, 34], [0, 1, 1, 0], {...cl, easing: Easing.inOut(Easing.quad)})}} />;
};
export const Film: React.FC<{audio: string}> = ({audio}) => {
  const t = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {SHOTS.map(([n, a, b]) => (
        <Sequence key={n} from={f(a)} durationInFrames={f(b) - f(a)} premountFor={12}>
          <OffthreadVideo muted src={staticFile(`clips/${n}.mp4`)} style={{width: 1080, height: 1920}} />
        </Sequence>
      ))}
      <Sequence from={f(47) - 15} durationInFrames={36}><Dust /></Sequence>
      <Sequence from={f(1.2)} durationInFrames={f(4.6) - f(1.2)}><Place name="408 km up" sub="International Space Station" dur={f(4.6) - f(1.2)} /></Sequence>
      <Sequence from={f(20.2)} durationInFrames={f(57.4) - f(20.2)}><Tag dur={f(57.4) - f(20.2)} /></Sequence>
      {PLACES.map(([n, s, a, b]) => (
        <Sequence key={n} from={f(a)} durationInFrames={f(b) - f(a)}><Place name={n} sub={s} dur={f(b) - f(a)} /></Sequence>
      ))}
      <Sequence from={f(61.6)} durationInFrames={f(65.4) - f(61.6)}><Place name="The real plan" sub="NASA will guide it down, over empty ocean." dur={f(65.4) - f(61.6)} /></Sequence>
      <Sequence from={f(65.9)} durationInFrames={f(69.4) - f(65.9)}><Place name="Point Nemo" sub="South Pacific. The farthest place from any land." dur={f(69.4) - f(65.9)} /></Sequence>
      <Sequence from={f(75.9)}><EndCard /></Sequence>
      <AbsoluteFill style={{background: '#000', opacity: Math.max(interpolate(t, [0, 10], [1, 0], cl), interpolate(t, [1880, 1895], [0, 1], cl))}} />
      <Audio src={staticFile(audio)} />
    </AbsoluteFill>
  );
};
