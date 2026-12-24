import React from 'react';
import {AbsoluteFill, Audio, Easing, Img, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {FONT_CSS} from './fonts';
import timeline from './timeline.json';

type Shot = {id: string; from: number; to: number; fade: number};
const shots = timeline as Shot[];
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const soft = Easing.bezier(0.22, 0.61, 0.36, 1);

if (typeof document !== 'undefined') {
  const el = document.createElement('style');
  el.textContent = FONT_CSS;
  document.head.appendChild(el);
  [300, 400, 500, 600].forEach((w) => document.fonts.load(`${w} 40px Barlow`)); // embedded, ready long before the first title
}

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

const text: React.CSSProperties = {fontFamily: 'Barlow', color: '#F2F6F7', textShadow: '0 1px 6px rgba(0,8,16,.55), 0 0 22px rgba(0,8,16,.55)'};

// [frame, metres]
const DEPTH: [number, number][] = [[540, 4], [645, 28], [757, 108], [765, 120], [870, 176], [948, 260], [958, 430], [1002, 455], [1012, 690], [1056, 715], [1068, 800], [1266, 960], [1274, 1090], [1314, 1115], [1322, 1490], [1356, 1510], [1364, 2080], [1398, 2100], [1406, 2690], [1440, 2710], [1448, 3080], [1500, 3110], [1508, 3760], [1542, 3790], [1556, 3940], [1668, 4020], [1694, 5180], [1776, 5420], [1902, 5480], [1980, 6020], [1996, 6900], [2100, 7960], [2112, 8010], [2168, 8040], [2190, 10880], [2212, 10935], [2596, 10935]]; // holds while each animal is on screen
const Depth: React.FC = () => {
  const f = useCurrentFrame();
  if (f < 548 || f > 2600 || (f >= 2250 && f < 2310)) return null; // the sonar screen fills the picture there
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
  [1272, 1322, 'MIDNIGHT ZONE', '1,000 – 4,000 m'],
  [1680, 1768, 'ABYSSAL ZONE', '4,000 – 6,000 m'],
  [1994, 2090, 'HADAL ZONE', '6,000 – 11,000 m'],
];
const NAMES: [number, number, string][] = [
  [668, 752, 'Whale shark'], [962, 1000, 'Deep-sea jelly'], [1012, 1052, 'Comb jelly'],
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
          <div style={{...text, position: 'absolute', left: 74, top: 304, fontWeight: 600, fontSize: 50, letterSpacing: 1, textShadow: '0 1px 6px rgba(0,8,16,.7), 0 0 26px rgba(0,8,16,.7)'}}>{n}</div>
        )}
      </Fade>
    ))}
  </>
);

const Titles: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <>
      <Fade a={12} b={140} i={22} o={16}>
        {(k) => (
          <div style={{...text, position: 'absolute', left: 0, right: 0, top: 0, paddingTop: 262, height: 760, textAlign: 'center', background: 'linear-gradient(180deg, rgba(10,24,40,.62) 0%, rgba(10,24,40,.50) 55%, rgba(10,24,40,0) 100%)'}}>
            <div style={{fontWeight: 300, fontSize: 168, lineHeight: 0.95, letterSpacing: 2 + 8 * (1 - k)}}>11,000</div>
            <div style={{fontWeight: 600, fontSize: 60, letterSpacing: 13, marginTop: 8, marginRight: -13}}>METRES BELOW</div>
            <div style={{fontWeight: 400, fontSize: 38, letterSpacing: 17, marginTop: 14, marginRight: -17, opacity: 0.9}}>THE UNKNOWN</div>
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
