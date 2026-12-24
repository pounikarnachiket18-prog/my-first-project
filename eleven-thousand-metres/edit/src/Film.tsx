import React from 'react';
import {AbsoluteFill, Audio, Easing, Img, continueRender, delayRender, interpolate, staticFile, useCurrentFrame} from 'remotion';
import timeline from './timeline.json';

type Shot = {id: string; from: number; to: number; fade: number};
const shots = timeline as Shot[];
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const soft = Easing.bezier(0.22, 0.61, 0.36, 1);

const wait = delayRender('fonts');
Promise.all(
  [300, 400, 500, 600].map((w) => new FontFace('Barlow', `url(${staticFile(`fonts/barlow-${w}.woff2`)})`, {weight: String(w)}).load()),
).then((f) => {
  f.forEach((x) => document.fonts.add(x));
  continueRender(wait);
});

/** Rendered frames. A shot runs `fade` frames past its end, under the start of the next one, for the dissolve. */
const Pictures: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <>
      {shots.map((s, i) => {
        if (f < s.from || f >= s.to + s.fade) return null;
        const prev = shots[i - 1]?.fade ?? 0;
        const opacity = prev ? interpolate(f, [s.from, s.from + prev], [1 / (prev + 1), 1], clamp) : 1;
        return <Img key={s.id} src={staticFile(`frames/${s.id}/${String(f - s.from).padStart(4, '0')}.jpg`)} style={{position: 'absolute', inset: 0, width: 1080, height: 1920, opacity}} />;
      })}
    </>
  );
};

const text: React.CSSProperties = {fontFamily: 'Barlow', color: '#F2F6F7', textShadow: '0 1px 18px rgba(0,8,16,.55)'};

// [frame, metres]
const DEPTH: [number, number][] = [[540, 4], [645, 28], [765, 96], [870, 180], [948, 260], [1002, 480], [1056, 730], [1266, 990], [1314, 1420], [1356, 2080], [1398, 2690], [1440, 3080], [1500, 3780], [1542, 3960], [1668, 5380], [1776, 5610], [1902, 5900], [1980, 6300], [2100, 8020], [2175, 10890], [2210, 10935], [2596, 10935]];
const Depth: React.FC = () => {
  const f = useCurrentFrame();
  if (f < 548 || f > 2600) return null;
  const m = interpolate(f, DEPTH.map((d) => d[0]), DEPTH.map((d) => d[1]), clamp);
  const dead = [[2591, 2594]].some(([a, b]) => f >= a && f <= b) || f > 2597;
  const o = interpolate(f, [548, 566], [0, 1], clamp) * (dead ? 0 : 1);
  return (
    <div style={{...text, position: 'absolute', right: 74, top: 300, width: 300, opacity: o * 0.92, textAlign: 'right'}}>
      <div style={{fontWeight: 500, fontSize: 25, letterSpacing: 6, opacity: 0.75}}>DEPTH</div>
      <div style={{fontWeight: 300, fontSize: 76, lineHeight: 1.04, fontVariantNumeric: 'tabular-nums'}}>
        {Math.round(m).toLocaleString('en-US')}
        <span style={{fontSize: 34, fontWeight: 400, marginLeft: 10, opacity: 0.8}}>m</span>
      </div>
      <div style={{position: 'relative', marginLeft: 'auto', marginTop: 14, width: 2, height: 210, background: 'rgba(242,246,247,.28)'}}>
        <div style={{position: 'absolute', right: 0, top: (m / 10935) * 210 - 1, width: 22, height: 2, background: '#F2F6F7'}} />
      </div>
    </div>
  );
};

const Fade: React.FC<{a: number; b: number; children: (k: number) => React.ReactNode; i?: number; o?: number}> = ({a, b, children, i = 16, o = 12}) => {
  const f = useCurrentFrame();
  if (f < a || f > b) return null;
  return <div style={{opacity: interpolate(f, [a, a + i, b - o, b], [0, 1, 1, 0], clamp)}}>{children(soft(interpolate(f, [a, a + 30], [0, 1], clamp)))}</div>;
};

const ZONES: [number, number, string, string][] = [
  [552, 640, 'SUNLIGHT ZONE', '0 – 200 m'],
  [882, 960, 'TWILIGHT ZONE', '200 – 1,000 m'],
  [1272, 1352, 'MIDNIGHT ZONE', '1,000 – 4,000 m'],
  [1680, 1768, 'ABYSSAL ZONE', '4,000 – 6,000 m'],
  [1994, 2090, 'HADAL ZONE', '6,000 – 11,000 m'],
];
const NAMES: [number, number, string][] = [
  [668, 752, 'Whale shark'], [958, 1000, 'Hatchetfish and deep-sea jelly'], [1012, 1052, 'Comb jelly'],
  [1326, 1354, 'Black dragonfish'], [1366, 1396, 'Giant isopod'], [1408, 1438, 'Gulper eel'], [1450, 1498, 'Anglerfish'], [1510, 1540, 'Dumbo octopus'],
  [1788, 1838, 'Tripod fish'], [1852, 1898, 'Sea pig'], [2112, 2170, 'Hadal snailfish'],
];
const Labels: React.FC = () => (
  <>
    {ZONES.map(([a, b, n, r]) => (
      <Fade key={n} a={a} b={b}>
        {(k) => (
          <div style={{...text, position: 'absolute', left: 74, top: 300}}>
            <div style={{fontWeight: 600, fontSize: 60, letterSpacing: 5 + 5 * (1 - k), lineHeight: 1}}>{n}</div>
            <div style={{fontWeight: 400, fontSize: 33, letterSpacing: 2, marginTop: 12, opacity: 0.85}}>{r}</div>
          </div>
        )}
      </Fade>
    ))}
    {NAMES.map(([a, b, n]) => (
      <Fade key={n} a={a} b={b} i={9} o={7}>
        {() => (
          <div style={{...text, position: 'absolute', left: 74, bottom: 420, fontWeight: 500, fontSize: 42, letterSpacing: 1}}>{n}</div>
        )}
      </Fade>
    ))}
  </>
);

const Titles: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <>
      <Fade a={192} b={266} i={18} o={14}>
        {(k) => (
          <div style={{...text, position: 'absolute', left: 0, right: 0, top: 360, textAlign: 'center'}}>
            <div style={{fontWeight: 300, fontSize: 172, lineHeight: 0.95, letterSpacing: 2 + 8 * (1 - k)}}>11,000</div>
            <div style={{fontWeight: 600, fontSize: 63, letterSpacing: 13, marginTop: 14, marginRight: -13}}>METRES BELOW</div>
          </div>
        )}
      </Fade>
      {f >= 2600 && <AbsoluteFill style={{background: '#000'}} />}
      {f >= 2637 && (
        <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', background: '#000'}}>
          <div style={{...text, textShadow: 'none', textAlign: 'center', fontWeight: 500, fontSize: 104, lineHeight: 1.12, letterSpacing: interpolate(f, [2637, 2700], [7, 9.5]), opacity: interpolate(f, [2637, 2643, 2686, 2699], [0, 1, 1, 0], clamp)}}>
            WHAT IS
            <br />
            DOWN THERE?
          </div>
        </AbsoluteFill>
      )}
    </>
  );
};

export const Film: React.FC = () => (
  <AbsoluteFill style={{background: '#000'}}>
    <Pictures />
    <AbsoluteFill style={{opacity: 1, background: 'linear-gradient(180deg, rgba(0,8,16,.22) 0%, rgba(0,8,16,0) 30%)'}} />
    <Depth />
    <Labels />
    <Titles />
    <Audio src={staticFile('mix.wav')} />
  </AbsoluteFill>
);
