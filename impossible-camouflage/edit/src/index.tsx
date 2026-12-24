import React from 'react';
import {AbsoluteFill, Audio, Composition, OffthreadVideo, continueRender, delayRender, interpolate, registerRoot, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import data from './captions.json';

const wait = delayRender('fonts');
Promise.all([['devanagari', 'U+0900-097F, U+200C-200D, U+20B9, U+25CC'], ['latin', 'U+0000-00FF, U+2000-206F']].map(([s, r]) =>
  new FontFace('Baloo', `url(${staticFile(`fonts/baloo-2-${s}-800-normal.woff2`)})`, {weight: '800', unicodeRange: r}).load().then((f) => document.fonts.add(f)),
)).then(() => continueRender(wait));

// The words that carry the story are picked out in signal yellow.
const HOT = ['warship', 'island', 'America', 'problem', '1942', 'Evergreen', 'USS', 'planes', 'plane', 'ग़ायब', 'पेड़', 'सारे', 'lantern', 'Just', 'KnowIt.', 'KnowIt', 'V', 'shape', 'मर', 'नामुमकिन', 'काल्पनिक'];
const bare = (w: string) => w.replace(/[“”।?,!]/g, '');
const stroke = {WebkitTextStroke: '15px #14100f', paintOrder: 'stroke fill', textShadow: '0 7px 0 rgba(20,16,15,.55), 0 10px 26px rgba(0,0,0,.45)'} as React.CSSProperties;

const Caption: React.FC = () => {
  const {fps} = useVideoConfig(); const t = useCurrentFrame() / fps;
  const c = data.caps.find((x) => t >= x.a && t < x.b); if (!c) return null;
  const k = interpolate(t - c.a, [0, 0.08, 0.16], [0.86, 1.04, 1], {extrapolateRight: 'clamp'}); const o = interpolate(t - c.a, [0, 0.06], [0, 1], {extrapolateRight: 'clamp'});
  return (
    <div style={{position: 'absolute', left: 90, right: 90, top: 1330, height: 260, display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: o, transform: `scale(${k})`}}>
      <div style={{fontFamily: 'Baloo', fontWeight: 800, fontSize: 82, lineHeight: 1.18, wordSpacing: 8, textAlign: 'center', color: '#fff', textWrap: 'balance', ...stroke} as React.CSSProperties}>
        {c.t.split(' ').map((w, i) => <React.Fragment key={i}>{i ? ' ' : ''}<span style={{color: HOT.includes(bare(w)) ? '#ffd23d' : '#fff'}}>{w}</span></React.Fragment>)}
      </div>
    </div>
  );
};
const Fiction: React.FC = () => {
  const {fps} = useVideoConfig(); const t = useCurrentFrame() / fps; const o = interpolate(t, [0.2, 0.5, 4.6, 5.1], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return <div style={{position: 'absolute', top: 250, width: '100%', textAlign: 'center', fontFamily: 'Baloo', fontWeight: 800, fontSize: 36, color: '#fff', opacity: o * 0.92, textShadow: '0 2px 10px rgba(0,0,0,.75), 0 0 3px rgba(0,0,0,.8)'}}>एक काल्पनिक कहानी · A fictional story</div>;
};
const Film: React.FC = () => <AbsoluteFill style={{background: '#000'}}><OffthreadVideo src={staticFile('picture.mp4')} muted /><Audio src={staticFile('master.wav')} /><Fiction /><Caption /></AbsoluteFill>;
registerRoot(() => <Composition id="Film" component={Film} width={1080} height={1920} fps={30} durationInFrames={data.frames} />);
