import React, {useState} from 'react';
import {AbsoluteFill, Audio, Easing, Img, OffthreadVideo, Sequence, continueRender, delayRender, interpolate, random, staticFile, useCurrentFrame} from 'remotion';
import story from './story.json';
import {BUBBLES, Bubble} from './Film';

// Stories-channel cut: hook, Devanagari subtitles, payoff and end card. All text sits here, never inside the scenes.
const YEL = '#FFD60A', WHT = '#fff', INK = '#0a0a0c';
const useFonts = () => {
  const [h] = useState(() => delayRender('fonts'));
  React.useEffect(() => {
    Promise.all([['Sub', 'Mukta-800'], ['Hook', 'Inter-800']].map(([n, f]) => new FontFace(n, `url(${staticFile(`fonts/${f}.woff2`)})`, {weight: '800'}).load().then((x) => document.fonts.add(x)))).then(() => continueRender(h));
  }, [h]);
};
const text = (size: number, line = 7): React.CSSProperties => ({fontFamily: 'Sub, Hook', fontWeight: 800, fontSize: size, lineHeight: 1.22, textAlign: 'center', color: WHT, WebkitTextStroke: `${line * 2}px ${INK}`, paintOrder: 'stroke fill', filter: 'drop-shadow(0 5px 9px rgba(0,0,0,.75))'});
const Block: React.FC<{y: number; children: React.ReactNode; style?: React.CSSProperties}> = ({y, children, style}) => <div style={{position: 'absolute', left: 80, right: 80, top: y, transform: 'translateY(-50%)', display: 'flex', flexDirection: 'column', alignItems: 'center', ...style}}>{children}</div>;
const LINE = 1400; // centre of the subtitles: above the app's own caption and buttons

type W = [string, boolean];
const Card: React.FC<{w: W[]; kind: string}> = ({w, kind}) => {
  const f = useCurrentFrame(), pop = interpolate(f, [0, 4], [kind === 'end' ? 1 : 0.88, 1], {extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)}), fade = kind === 'end' ? interpolate(f, [0, 8], [0, 1], {extrapolateRight: 'clamp'}) : 1;
  const len = w.map((x) => x[0]).join(' ').length, rows = kind === 'big' ? [w.slice(0, 1), w.slice(1)] : kind === 'end' ? [w.slice(0, 5), w.slice(5)] : [w], size = kind === 'big' ? 124 : kind === 'end' ? 88 : Math.min(98, 1880 / len);
  return <Block y={kind === 'end' ? 1430 : LINE} style={{transform: `translateY(-50%) scale(${pop})`, opacity: fade}}>
    {rows.map((r, i) => <div key={i} style={{...text(size, kind === 'big' ? 9 : 7), whiteSpace: 'nowrap'}}>{r.map(([s, hot], j) => <span key={j} style={{color: hot ? YEL : WHT}}>{j ? ' ' : ''}{s}</span>)}</div>)}
  </Block>;
};
const Hook: React.FC = () => <Block y={1085}>
  {[['JUDGE NE', WHT, 118], ['VIDEO CALL PAR', YEL, 108], ['KUCH AISA DEKHA...', WHT, 88]].map(([s, c, z], i) => <div key={i} style={{...text(z as number, 9), fontFamily: 'Hook', lineHeight: 1.1, letterSpacing: -2, color: c as string, whiteSpace: 'nowrap'}}>{s}</div>)}
</Block>;
const EndCard: React.FC = () => {
  const f = useCurrentFrame(), k = interpolate(f, [0, 6], [0, 1], {extrapolateRight: 'clamp'});
  return <Block y={1604} style={{opacity: k}}><div style={{fontFamily: 'Hook', fontWeight: 800, fontSize: 38, color: INK, background: YEL, borderRadius: 40, padding: '14px 34px', boxShadow: '0 6px 18px rgba(0,0,0,.4)'}}>Follow @justknowitstories.co</div></Block>;
};
const Finish: React.FC = () => {
  const f = useCurrentFrame(), dx = Math.floor(random(`x${f}`) * 200), dy = Math.floor(random(`y${f}`) * 200);
  return <>
    <AbsoluteFill style={{background: 'radial-gradient(ellipse 78% 72% at 50% 47%, rgba(0,0,0,0) 62%, rgba(10,5,3,.34) 100%)'}} />
    <svg width={1280} height={2120} style={{position: 'absolute', left: -dx, top: -dy, opacity: 0.045, mixBlendMode: 'overlay'}}><filter id="g"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves={2} seed={3} /><feColorMatrix type="saturate" values="0" /></filter><rect width="100%" height="100%" filter="url(#g)" /></svg>
  </>;
};
export const Story: React.FC = () => {
  useFonts(); const f = useCurrentFrame(), safe = story.segs[story.segs.length - 1].start, dawn = interpolate(f, [safe - 5, safe, safe + 12], [0, 0.85, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return <AbsoluteFill style={{background: '#000'}}>
    {story.segs.map((s) => <Sequence key={s.id} from={s.start} durationInFrames={s.frames}><OffthreadVideo muted src={staticFile(`story/${s.id}.mp4`)} style={{width: 1080, height: 1920}} />{BUBBLES[s.id] ? <Bubble b={{...BUBBLES[s.id], from: 5}} /> : null}</Sequence>)}
    <Finish /><AbsoluteFill style={{background: '#fff1d6', opacity: dawn}} />
    <Sequence durationInFrames={story.hook}><Hook /></Sequence>
    {story.subs.map((s, i) => <Sequence key={i} from={s.a} durationInFrames={s.b - s.a}><Card w={s.w as W[]} kind={s.kind} /></Sequence>)}
    <Sequence from={story.card}><EndCard /></Sequence>
    <Audio src={staticFile('audio/story.wav')} />
  </AbsoluteFill>;
};
export const StoryCover: React.FC = () => {
  useFonts();
  return <AbsoluteFill style={{background: '#000'}}><Img src={staticFile('story/cover.jpg')} style={{width: 1080, height: 1920, transform: 'scale(1.4)', transformOrigin: '4% 34%'}} />
    <AbsoluteFill style={{background: 'linear-gradient(rgba(0,0,0,.55), rgba(0,0,0,0) 48%)'}} />
    <Block y={470}>{['JUDGE NE', 'CHUPCHAP', 'POLICE BHEJI!'].map((s, i) => <div key={i} style={{...text([140, 158, 128][i], 11), fontFamily: 'Hook', lineHeight: 1.08, letterSpacing: -3, color: YEL, whiteSpace: 'nowrap'}}>{s}</div>)}</Block>
  </AbsoluteFill>;
};
