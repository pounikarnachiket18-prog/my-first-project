import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {COUNTRIES, PINS} from '../geo';
import {C, F, shadow, rise, lerp, saidF} from '../theme';
import {wipe, GP} from './basic';

// Projection must match geo.ts: x=(lon-100)*cos18°*100, y=-(lat-18)*100
const P = (lon: number, lat: number): [number, number] => [(lon - 100) * Math.cos((18 * Math.PI) / 180) * 100, -(lat - 18) * 100];

const LABELS: {t: string; at: [number, number]; size: number; z: number}[] = [
  {t: 'थाईलैंड', at: P(100.9, 15.6), size: 46, z: 0},
  {t: 'म्यांमार', at: P(96.4, 21.0), size: 34, z: 0},
  {t: 'लाओस', at: P(102.9, 19.6), size: 34, z: 0},
  {t: 'कंबोडिया', at: P(104.8, 12.6), size: 30, z: 0},
  {t: 'वियतनाम', at: P(106.2, 16.2), size: 30, z: 0},
  {t: 'चीन', at: P(102.6, 23.6), size: 30, z: 0},
];

/** S06: relief-style map, push from the region to Chiang Rai with pin and date. */
export const MapGfx: React.FC<GP> = ({t0, dur}) => {
  const f = useCurrentFrame();
  // camera: centre + visible width in map units
  const k = lerp(f, [0, dur - 10], [0, 1]);
  const cx = lerp(f, [0, dur - 10], [60, PINS.tham[0] + 30]);
  const cy = lerp(f, [0, dur - 10], [120, PINS.tham[1] + 10]);
  const w = 2300 * Math.pow(420 / 2300, k);
  const s = 1920 / w;
  const X = (x: number) => (x - cx) * s + 960;
  const Y = (y: number) => (y - cy) * s + 540;
  const tPin = saidF(t0, 'N01', 'उत्तरी');
  const pin = rise(f, tPin, 16);
  const grid: React.ReactNode[] = [];
  for (let lon = 90; lon <= 112; lon += 2) {
    const [x] = P(lon, 0);
    grid.push(<line key={'o' + lon} x1={X(x)} x2={X(x)} y1={0} y2={1080} stroke="rgba(160,190,200,0.07)" strokeWidth={1} />);
  }
  for (let lat = 4; lat <= 28; lat += 2) {
    const [, y] = P(100, lat);
    grid.push(<line key={'a' + lat} y1={Y(y)} y2={Y(y)} x1={0} x2={1920} stroke="rgba(160,190,200,0.07)" strokeWidth={1} />);
  }
  const [px, py] = [X(PINS.tham[0]), Y(PINS.tham[1])];
  const [crx, cry] = [X(PINS.chiangrai[0]), Y(PINS.chiangrai[1])];
  const [bkx, bky] = [X(PINS.bangkok[0]), Y(PINS.bangkok[1])];
  const ring = (f % 40) / 40;
  return (
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%, #13232b 0%, #0a1317 55%, #05080a 100%)'}}>
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        <defs>
          <filter id="landglow" x="-20%" y="-20%" width="140%" height="140%">
            <feGaussianBlur stdDeviation="6" />
          </filter>
          <linearGradient id="landfill" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#2c3a34" />
            <stop offset="1" stopColor="#1d2925" />
          </linearGradient>
        </defs>
        {grid}
        <g transform={`translate(${960 - cx * s},${540 - cy * s}) scale(${s})`}>
          {Object.entries(COUNTRIES).map(([n, d]) =>
            n === 'Thailand' ? null : <path key={n} d={d} fill="#161d20" stroke="#36434a" strokeWidth={1.2 / s} />,
          )}
          <path d={COUNTRIES.Thailand} fill={C.amber} opacity={0.18} filter="url(#landglow)" />
          <path d={COUNTRIES.Thailand} fill="url(#landfill)" stroke={C.amber} strokeOpacity={0.85} strokeWidth={1.8 / s} />
        </g>
      </svg>
      {LABELS.map((l) => (
        <div key={l.t} style={{position: 'absolute', left: X(l.at[0]), top: Y(l.at[1]), transform: 'translate(-50%,-50%)', fontFamily: F.hi, fontWeight: l.t === 'थाईलैंड' ? 500 : 300, fontSize: l.size, color: l.t === 'थाईलैंड' ? C.ink : C.faint, whiteSpace: 'nowrap', opacity: lerp(f, [0, 10, 70, 95], [0, 1, 1, 0])}}>
          {l.t}
        </div>
      ))}
      {/* close-up context: Myanmar is just across the border from the cave */}
      <div style={{position: 'absolute', left: X(P(99.55, 20.72)[0]), top: Y(P(99.55, 20.72)[1]), transform: 'translate(-50%,-50%)', fontFamily: F.hi, fontWeight: 300, fontSize: 30, color: C.faint, whiteSpace: 'nowrap', opacity: rise(f, tPin + 24, 16)}}>
        म्यांमार
      </div>
      {/* Bangkok reference, fades as we push in */}
      <div style={{position: 'absolute', left: bkx, top: bky, opacity: lerp(f, [8, 20, 55, 75], [0, 1, 1, 0])}}>
        <div style={{position: 'absolute', width: 10, height: 10, borderRadius: 5, background: C.ink, transform: 'translate(-50%,-50%)'}} />
        <div style={{position: 'absolute', left: 16, top: -18, fontFamily: F.hi, fontSize: 30, color: C.dim, whiteSpace: 'nowrap'}}>बैंकॉक</div>
      </div>
      {/* Chiang Rai city */}
      <div style={{position: 'absolute', left: crx, top: cry, opacity: rise(f, tPin + 18, 14)}}>
        <div style={{position: 'absolute', width: 10, height: 10, borderRadius: 5, background: C.dim, transform: 'translate(-50%,-50%)'}} />
        <div style={{position: 'absolute', left: 16, top: -14, fontFamily: F.hi, fontWeight: 300, fontSize: 30, color: C.dim, whiteSpace: 'nowrap', textShadow: shadow}}>चियांग राय शहर</div>
      </div>
      {/* Tham Luang pin */}
      <div style={{position: 'absolute', left: px, top: py}}>
        <svg width={120} height={120} style={{position: 'absolute', left: -60, top: -60, overflow: 'visible'}}>
          <circle cx={60} cy={60} r={9 * pin} fill={C.amber} />
          <circle cx={60} cy={60} r={(12 + 34 * ring) * pin} fill="none" stroke={C.amber} strokeWidth={2} opacity={(1 - ring) * pin} />
        </svg>
        <div style={{position: 'absolute', left: 34, top: -58, whiteSpace: 'nowrap', textShadow: shadow, opacity: pin}}>
          <div style={{fontFamily: F.hi, fontWeight: 700, fontSize: 50, color: C.ink, ...wipe(rise(f, tPin + 4, 20))}}>थाम लुआंग गुफा</div>
          <div style={{fontFamily: F.hi, fontWeight: 300, fontSize: 32, color: C.dim, opacity: rise(f, tPin + 14, 14)}}>माए साई ज़िला · चियांग राय प्रांत</div>
        </div>
      </div>
      {/* Date stamp */}
      <div style={{position: 'absolute', left: 120, top: 90, textShadow: shadow, opacity: rise(f, 6, 14)}}>
        <div style={{height: 2, width: 90 * rise(f, 6, 18), background: C.amber, marginBottom: 16}} />
        <div style={{fontFamily: F.hi, fontWeight: 700, fontSize: 84, color: C.ink, lineHeight: 1, ...wipe(rise(f, 6, 20))}}>23 जून 2018</div>
        <div style={{fontFamily: F.hi, fontWeight: 300, fontSize: 34, color: C.dim, marginTop: 12, opacity: rise(f, 18, 14)}}>उत्तरी थाईलैंड</div>
      </div>
    </AbsoluteFill>
  );
};
