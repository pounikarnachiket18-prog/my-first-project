import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {C, F, shadow, rise, life, lerp, saidF, said, FPS} from '../theme';
import {wipe, GP} from './basic';

const chip: React.CSSProperties = {
  fontFamily: F.hi, fontWeight: 500, fontSize: 36, color: C.ink, padding: '8px 22px 10px',
  background: C.panel, border: `1px solid ${C.line}`, borderRadius: 4, display: 'flex', alignItems: 'center', gap: 12,
};
const dot = (c: string) => <span style={{width: 9, height: 9, borderRadius: 5, background: c, display: 'inline-block'}} />;

/** Dark, slowly drifting backdrop for graphics-only shots. */
export const Backdrop: React.FC<{tint?: string}> = ({tint = '#0f1c22'}) => {
  const f = useCurrentFrame();
  const x = 50 + 8 * Math.sin(f / 70), y = 40 + 6 * Math.cos(f / 90);
  return <AbsoluteFill style={{background: `radial-gradient(ellipse at ${x}% ${y}%, ${tint} 0%, #070b0d 55%, #030405 100%)`}} />;
};

/* ------------------------------------------------------------------ TITLE */
export const Title: React.FC<GP> = ({dur}) => {
  const f = useCurrentFrame();
  const p = rise(f, 4, 34);
  const disp = lerp(f, [4, 44], [26, 0]);
  return (
    <AbsoluteFill style={{background: '#000', alignItems: 'center', justifyContent: 'center'}}>
      <svg width="0" height="0" style={{position: 'absolute'}}>
        <filter id="ripple">
          <feTurbulence type="fractalNoise" baseFrequency={`0.012 0.03`} numOctaves={2} seed={Math.floor(f / 2)} />
          <feDisplacementMap in="SourceGraphic" scale={disp} />
        </filter>
      </svg>
      <div style={{textAlign: 'center', opacity: life(f, dur, 1, 10)}}>
        <div style={{fontFamily: F.lat, fontWeight: 500, fontSize: 24, letterSpacing: 14, color: C.amber, opacity: rise(f, 16, 18), marginBottom: 18}}>THAILAND · 2018</div>
        <svg width={1400} height={260} style={{display: 'block', margin: '0 auto', overflow: 'visible', ...wipe(p)}}>
          <defs>
            <radialGradient id="caust" cx={`${20 + f * 0.9}%`} cy="40%" r="60%">
              <stop offset="0" stopColor="#fff6e6" />
              <stop offset="0.3" stopColor={C.ink} />
              <stop offset="0.6" stopColor="#cfc6b8" />
              <stop offset="1" stopColor={C.ink} />
            </radialGradient>
          </defs>
          <text x={700} y={190} textAnchor="middle" fontFamily="Tiro" fontSize={200} fill="url(#caust)" filter="url(#ripple)">थाम लुआंग</text>
        </svg>
        <div style={{fontFamily: F.hi, fontWeight: 300, fontSize: 48, color: C.dim, marginTop: 6, opacity: rise(f, 24, 20)}}>गुफा का रेस्क्यू</div>
      </div>
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ FLAGS */
export const Flags: React.FC<GP> = ({t0, dur}) => {
  const f = useCurrentFrame();
  const rows: [string, string, string][][] = [
    [['थाई नेवी सील्स', 'थाई नेवी', C.amber], ['सैनिक', 'सैनिक', C.amber], ['पुलिस', 'पुलिस', C.amber]],
    [['ब्रिटेन', 'ब्रिटेन', C.water], ['ऑस्ट्रेलिया', 'ऑस्ट्रेलिया', C.water], ['चीन', 'चीन', C.water], ['अमेरिका', 'अमेरिका', C.water], ['+ कई देश', 'कई देशों', C.water]],
  ];
  const o = life(f, dur, 1, 16);
  return (
    <div style={{position: 'absolute', left: 120, top: 96, display: 'flex', flexDirection: 'column', gap: 14, opacity: o}}>
      {rows.map((r, i) => (
        <div key={i} style={{display: 'flex', gap: 12}}>
          {r.map(([label, cue, c]) => {
            const p = rise(f, saidF(t0, 'N12', cue) - 3, 12);
            return (
              <div key={label} style={{...chip, opacity: p, transform: `translateY(${(1 - p) * 14}px)`}}>
                {dot(c)}
                {label}
              </div>
            );
          })}
        </div>
      ))}
    </div>
  );
};

/* ------------------------------------------------------------------ DAYS */
export const Days: React.FC<GP> = ({dur}) => {
  const f = useCurrentFrame();
  const day = Math.min(9, 2 + Math.floor(lerp(f, [6, dur - 22], [0, 7.999], (x) => x)));
  const o = life(f, dur, 8, 10);
  return (
    <div style={{position: 'absolute', right: 150, top: 120, textAlign: 'right', opacity: o, textShadow: shadow}}>
      <div style={{fontFamily: F.hi, fontWeight: 300, fontSize: 44, color: C.dim}}>दिन</div>
      <div style={{fontFamily: F.lat, fontWeight: 700, fontSize: 190, lineHeight: 0.95, color: C.ink, fontVariantNumeric: 'tabular-nums'}}>{day}</div>
      <div style={{display: 'flex', gap: 8, justifyContent: 'flex-end', marginTop: 18}}>
        {Array.from({length: 9}, (_, i) => (
          <div key={i} style={{width: 16, height: 4, background: i < day ? C.amber : C.line}} />
        ))}
      </div>
      <div style={{fontFamily: F.hi, fontWeight: 300, fontSize: 30, color: C.faint, marginTop: 12}}>23 जून से</div>
    </div>
  );
};

/* ------------------------------------------------------------------ SUBS (recorded dialogue) */
export const Subs: React.FC<GP> = ({t0}) => {
  const f = useCurrentFrame();
  const items = [
    {id: 'N23a', who: 'डाइवर', en: '“How many of you?”', hi: 'तुम कितने हो?'},
    {id: 'N23b', who: 'अदुल', en: '“Thirteen.”', hi: 'तेरह।'},
  ];
  return (
    <>
      {items.map((it, i) => {
        const a = saidF(t0, it.id) - 4;
        const nxt = i + 1 < items.length ? saidF(t0, items[i + 1].id) - 4 : a + 70;
        const o = lerp(f, [a, a + 6, nxt - 4, nxt], [0, 1, 1, 0]);
        return (
          <div key={it.id} style={{position: 'absolute', left: 0, right: 0, bottom: 72, textAlign: 'center', opacity: o, textShadow: shadow}}>
            <div style={{fontFamily: F.hi, fontWeight: 500, fontSize: 28, color: C.amber, marginBottom: 4}}>{it.who}</div>
            <div style={{fontFamily: F.lat, fontWeight: 500, fontStyle: 'italic', fontSize: 54, color: C.ink}}>{it.en}</div>
            <div style={{fontFamily: F.hi, fontWeight: 300, fontSize: 36, color: C.dim, marginTop: 2}}>{it.hi}</div>
          </div>
        );
      })}
    </>
  );
};

/* ------------------------------------------------------------------ THREE WAYS */
const Icon: React.FC<{k: number; p: number}> = ({k, p}) => {
  const s = {fill: 'none', stroke: C.ink, strokeWidth: 3, strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const};
  const dash = {strokeDasharray: 400, strokeDashoffset: 400 * (1 - p)};
  if (k === 0)
    return (
      <svg width="120" height="120" viewBox="0 0 120 120">
        <path d="M34 18 H86 M34 102 H86 M40 18 C40 50 80 60 80 102 M80 18 C80 50 40 60 40 102" {...s} style={dash} />
        <path d="M50 92 H70 L60 78 Z" fill={C.amber} opacity={p} />
      </svg>
    );
  if (k === 1)
    return (
      <svg width="120" height="120" viewBox="0 0 120 120">
        <path d="M20 40 Q60 22 100 40 M60 40 V100 M52 52 L68 60 M52 66 L68 74 M52 80 L68 88 M60 100 L60 108" {...s} style={dash} />
        <circle cx="60" cy="110" r="3" fill={C.amber} opacity={p} />
      </svg>
    );
  return (
    <svg width="120" height="120" viewBox="0 0 120 120">
      <path d="M14 42 Q29 32 44 42 T74 42 T104 42 M14 62 Q29 52 44 62 T74 62 T104 62" {...s} stroke={C.water} style={dash} />
      <path d="M60 70 V104 M48 92 L60 104 L72 92" {...s} style={dash} />
    </svg>
  );
};

export const ThreeWays: React.FC<GP> = ({dur}) => {
  const f = useCurrentFrame();
  const items = ['इंतज़ार', 'ड्रिल', 'डाइव'];
  return (
    <AbsoluteFill>
      <Backdrop />
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: life(f, dur, 8, 8)}}>
        <div style={{fontFamily: F.hi, fontWeight: 300, fontSize: 46, color: C.dim, marginBottom: 70, opacity: rise(f, 2, 14)}}>बाहर निकालने के रास्ते</div>
        <div style={{display: 'flex', gap: 120}}>
          {items.map((t, i) => {
            const p = rise(f, 10 + i * 12, 18);
            return (
              <div key={t} style={{width: 300, textAlign: 'center', opacity: p, transform: `translateY(${(1 - p) * 30}px)`}}>
                <div style={{fontFamily: F.lat, fontWeight: 700, fontSize: 30, color: C.amber, marginBottom: 18}}>{i + 1}</div>
                <Icon k={i} p={rise(f, 14 + i * 12, 26)} />
                <div style={{height: 1, width: 200, margin: '26px auto 20px', background: C.line}} />
                <div style={{fontFamily: F.hi, fontWeight: 700, fontSize: 62, color: C.ink}}>{t}</div>
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ CALENDAR */
export const Calendar: React.FC<GP> = ({dur}) => {
  const f = useCurrentFrame();
  const months = ['जुलाई', 'अगस्त', 'सितंबर', 'अक्टूबर', 'नवंबर'];
  const k = lerp(f, [14, dur - 30], [0, months.length - 1], (x) => x);
  const i = Math.min(months.length - 1, Math.floor(k));
  const flip = k - i;
  const flipA = i < months.length - 1 ? lerp(flip, [0.55, 1], [0, 90]) : 0;
  const page = (m: string, rot: number, z: number) => (
    <div style={{position: 'absolute', inset: 0, background: '#ECE6DA', borderRadius: 10, boxShadow: '0 20px 60px rgba(0,0,0,0.6)', transformOrigin: 'top center', transform: `perspective(1400px) rotateX(${rot}deg)`, zIndex: z, overflow: 'hidden'}}>
      <div style={{height: 110, background: '#2b3a40', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: F.lat, fontWeight: 600, fontSize: 30, letterSpacing: 10, color: '#ECE6DA'}}>2018</div>
      <div style={{fontFamily: F.hi, fontWeight: 700, fontSize: 104, color: '#1c2428', textAlign: 'center', marginTop: 46}}>{m}</div>
    </div>
  );
  return (
    <AbsoluteFill>
      <Backdrop tint="#1a1f22" />
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: life(f, dur, 8, 10)}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 110}}>
          <div style={{position: 'relative', width: 440, height: 400}}>
            {i + 1 < months.length ? page(months[i + 1], 0, 1) : null}
            {page(months[i], -flipA, 2)}
          </div>
          <div style={{width: 640, textShadow: shadow}}>
            <div style={{fontFamily: F.lat, fontWeight: 700, fontSize: 30, color: C.amber}}>1</div>
            <div style={{fontFamily: F.hi, fontWeight: 700, fontSize: 70, color: C.ink, marginTop: 6}}>इंतज़ार</div>
            <div style={{fontFamily: F.hi, fontWeight: 300, fontSize: 42, color: C.dim, marginTop: 14, opacity: rise(f, 30, 16)}}>मानसून ख़त्म होने तक</div>
            <div style={{fontFamily: F.hi, fontWeight: 700, fontSize: 96, color: C.ink, marginTop: 10, opacity: rise(f, dur - 40, 14)}}>
              ~4 <span style={{fontWeight: 300, fontSize: 60}}>महीने</span>
            </div>
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ MEASURE */
export const Measure: React.FC<GP> = ({t0, dur}) => {
  const f = useCurrentFrame();
  const a = saidF(t0, 'N30', 'अड़तीस') - 6;
  const p = rise(f, a, 22);
  const h = 250 * p;
  const o = life(f - a, dur - a, 6, 14);
  return (
    <div style={{position: 'absolute', left: 1240, top: 540 - 125, opacity: o, textShadow: shadow}}>
      <svg width={60} height={260} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
        <g stroke={C.amber} strokeWidth={3} fill="none">
          <line x1={30} x2={30} y1={125 - h / 2} y2={125 + h / 2} />
          <line x1={10} x2={50} y1={125 - h / 2} y2={125 - h / 2} />
          <line x1={10} x2={50} y1={125 + h / 2} y2={125 + h / 2} />
        </g>
      </svg>
      <div style={{position: 'absolute', left: 80, top: 70, whiteSpace: 'nowrap'}}>
        <div style={{fontFamily: F.lat, fontWeight: 700, fontSize: 84, color: C.ink, lineHeight: 1, ...wipe(rise(f, a + 8, 18))}}>38 <span style={{fontSize: 48, color: C.amber}}>CM</span></div>
        <div style={{fontFamily: F.hi, fontWeight: 300, fontSize: 36, color: C.dim, marginTop: 8, opacity: rise(f, a + 16, 14)}}>सबसे संकरा हिस्सा</div>
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------ O2 */
export const O2: React.FC<GP> = ({t0, dur}) => {
  const f = useCurrentFrame();
  const a = saidF(t0, 'N31', 'ऑक्सीजन') - 6;
  const b = saidF(t0, 'N31', 'इक्कीस') - 4;
  const c = saidF(t0, 'N31', 'पंद्रह') - 4;
  const lvl = f < c ? lerp(f, [b, b + 20], [0, 21]) : lerp(f, [c, c + 26], [21, 15]);
  const H = 420, top = 25;
  const y = (v: number) => H - (v / top) * H;
  const danger = lerp(f, [c, c + 26], [0, 1]);
  const col = `rgb(${233 + (217 - 233) * danger},${179 + (85 - 179) * danger},${92 + (63 - 92) * danger})`;
  return (
    <div style={{position: 'absolute', right: 430, top: 210, opacity: life(f - a, dur - a, 10, 14), textShadow: shadow}}>
      <div style={{fontFamily: F.hi, fontWeight: 500, fontSize: 40, color: C.ink, marginBottom: 20}}>ऑक्सीजन</div>
      <div style={{position: 'relative', width: 70, height: H, border: `1px solid ${C.line}`, background: 'rgba(0,0,0,0.35)'}}>
        <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: H - y(lvl), background: col, opacity: 0.85}} />
        <div style={{position: 'absolute', left: -14, width: 98, top: y(21), height: 2, background: C.ink, opacity: rise(f, b, 10)}} />
        <div style={{position: 'absolute', left: 100, top: y(21) - 30, whiteSpace: 'nowrap', opacity: rise(f, b, 10)}}>
          <span style={{fontFamily: F.lat, fontWeight: 700, fontSize: 44, color: C.ink}}>21%</span>
          <span style={{fontFamily: F.hi, fontWeight: 300, fontSize: 30, color: C.dim, marginLeft: 14}}>सामान्य हवा</span>
        </div>
        <div style={{position: 'absolute', left: 100, top: y(15) - 30, whiteSpace: 'nowrap', opacity: rise(f, c + 18, 10)}}>
          <span style={{fontFamily: F.lat, fontWeight: 700, fontSize: 44, color: C.red}}>~15%</span>
          <span style={{fontFamily: F.hi, fontWeight: 300, fontSize: 30, color: C.dim, marginLeft: 14}}>गुफा में</span>
        </div>
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------ LETTER */
const Note: React.FC<{lines: string[]; from: string; a: number; rot: number; x: number; y: number}> = ({lines, from, a, rot, x, y}) => {
  const f = useCurrentFrame();
  const p = rise(f, a, 16);
  return (
    <div style={{position: 'absolute', left: x, top: y, width: 600, padding: '40px 46px 36px', background: '#EEE7D8', backgroundImage: 'repeating-linear-gradient(0deg, transparent 0 57px, rgba(60,90,120,0.16) 57px 58px)', boxShadow: '0 24px 60px rgba(0,0,0,0.55)', transform: `rotate(${rot}deg) translateY(${(1 - p) * 40}px)`, opacity: p}}>
      {lines.map((l, i) => (
        <div key={i} style={{fontFamily: F.title, fontSize: 36, lineHeight: '58px', color: '#26323a', ...wipe(rise(f, a + 10 + i * 16, 22))}}>{l}</div>
      ))}
      <div style={{fontFamily: F.hi, fontWeight: 500, fontSize: 28, color: '#6b5a3e', marginTop: 10, textAlign: 'right', opacity: rise(f, a + 10 + lines.length * 16, 12)}}>— {from}</div>
    </div>
  );
};

export const Letter: React.FC<GP> = ({t0, dur}) => {
  const f = useCurrentFrame();
  const b = saidF(t0, 'N35', 'बच्चे लिखते');
  return (
    <div style={{position: 'absolute', inset: 0, opacity: life(f, dur, 1, 16)}}>
      <Note a={8} x={1160} y={150} rot={-2.5} from="कोच एक" lines={['सभी बच्चों के माता पिता को —', 'बच्चे अभी ठीक हैं।', 'मैं वादा करता हूँ, उनका पूरा', 'ख़याल रखूँगा। मुझे माफ़ करें।']} />
      <Note a={b} x={1230} y={600} rot={2} from="बच्चे" lines={['चिंता मत करो, हम सब ठीक हैं।']} />
      <div style={{position: 'absolute', left: 1170, top: 92, fontFamily: F.hi, fontWeight: 300, fontSize: 26, color: C.faint, opacity: rise(f, 14, 12), textShadow: shadow}}>चिट्ठियों का भावार्थ</div>
    </div>
  );
};

/* ------------------------------------------------------------------ PLAN */
export const Plan: React.FC<GP> = ({t0, dur}) => {
  const f = useCurrentFrame();
  const steps: [string, string][] = [
    ['बेहोशी की दवा', 'बेहोश'],
    ['फ़ुल फ़ेस मास्क', 'फ़ुल फ़ेस'],
    ['डाइवर साथ लाएगा', 'एक डाइवर'],
  ];
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 86, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 18, opacity: life(f, dur, 1, 16)}}>
      <div style={{fontFamily: F.hi, fontWeight: 700, fontSize: 40, color: C.amber, marginRight: 22, opacity: rise(f, saidF(t0, 'N38') - 2, 12), textShadow: shadow}}>प्लान</div>
      {steps.map(([t, cue], i) => {
        const p = rise(f, saidF(t0, 'N38', cue) - 4, 14);
        return (
          <React.Fragment key={t}>
            {i > 0 ? <div style={{width: 46, height: 2, background: C.amber, opacity: p, transform: `scaleX(${p})`, transformOrigin: 'left'}} /> : null}
            <div style={{...chip, fontSize: 38, padding: '12px 26px 14px', opacity: p, transform: `translateY(${(1 - p) * 14}px)`}}>
              <span style={{fontFamily: F.lat, fontWeight: 700, fontSize: 26, color: C.amber}}>{i + 1}</span>
              {t}
            </div>
          </React.Fragment>
        );
      })}
    </div>
  );
};

/* ------------------------------------------------------------------ RISK (tag TIMER) */
export const Risk: React.FC<GP> = ({t0, dur}) => {
  const f = useCurrentFrame();
  const a = 6, b = saidF(t0, 'N39', 'बार बार') - 4;
  const pulse = 0.5 + 0.5 * Math.sin((f / FPS) * Math.PI * 2 * 1.1);
  return (
    <div style={{position: 'absolute', right: 140, top: 96, display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: 14, opacity: life(f, dur, 1, 14)}}>
      <div style={{...chip, opacity: rise(f, a, 12), borderColor: `rgba(217,85,63,${0.4 + 0.5 * pulse})`}}>
        <span style={{width: 12, height: 12, borderRadius: 6, background: C.red, opacity: 0.4 + 0.6 * pulse, display: 'inline-block'}} />
        मास्क की सील = ज़िंदगी
      </div>
      <div style={{...chip, opacity: rise(f, b, 12)}}>
        {dot(C.amber)}
        रास्ते में दोबारा दवा
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------ CLOCK */
export const Clock: React.FC<GP> = ({dur}) => {
  const f = useCurrentFrame();
  const hrs = lerp(f, [0, dur], [0, 5], (x) => x);
  const R = 90;
  const hand = (ang: number, len: number, w: number, c: string) => (
    <line x1={0} y1={0} x2={len * Math.sin(ang)} y2={-len * Math.cos(ang)} stroke={c} strokeWidth={w} strokeLinecap="round" />
  );
  return (
    <div style={{position: 'absolute', right: 150, top: 110, textAlign: 'center', opacity: life(f, dur, 10, 12)}}>
      <svg width={2 * R + 20} height={2 * R + 20} viewBox={`${-R - 10} ${-R - 10} ${2 * R + 20} ${2 * R + 20}`}>
        <circle r={R} fill="rgba(0,0,0,0.35)" stroke={C.line} strokeWidth={2} />
        {Array.from({length: 12}, (_, i) => {
          const g = (i / 12) * Math.PI * 2;
          return <line key={i} x1={(R - 12) * Math.sin(g)} y1={-(R - 12) * Math.cos(g)} x2={(R - 4) * Math.sin(g)} y2={-(R - 4) * Math.cos(g)} stroke={C.dim} strokeWidth={2} />;
        })}
        {hand((hrs / 12) * Math.PI * 2 + 0.6, R * 0.5, 5, C.ink)}
        {hand(hrs * Math.PI * 2, R * 0.78, 3, C.amber)}
        <circle r={5} fill={C.amber} />
      </svg>
      <div style={{fontFamily: F.hi, fontWeight: 300, fontSize: 34, color: C.dim, marginTop: 10, textShadow: shadow}}>इंतज़ार</div>
    </div>
  );
};

/* ------------------------------------------------------------------ GRID: who is out */
export const Grid: React.FC<GP> = ({t0, dur, arg}) => {
  const f = useCurrentFrame();
  const final = parseInt(arg, 10);
  // frame at which each of the 13 circles fills (index 12 = coach)
  const at: number[] = Array(13).fill(1e9);
  let label: [string, number][] = [];
  if (final === 4) {
    ['पहला', 'दूसरा', 'तीसरा', 'चौथा'].forEach((w, i) => (at[i] = saidF(t0, 'N45', w)));
    label = [['8 जुलाई', 0]];
  } else {
    for (let i = 0; i < 4; i++) at[i] = -100;
    const d9 = saidF(t0, 'N46', 'चार और'), d10 = saidF(t0, 'N46', 'आख़िरी');
    for (let i = 4; i < 8; i++) at[i] = d9 + (i - 4) * 3;
    for (let i = 8; i < 12; i++) at[i] = d10 + (i - 8) * 3;
    at[12] = saidF(t0, 'N46', 'कोच') - 2;
    label = [['8 जुलाई', -100], ['9 जुलाई', d9], ['10 जुलाई', d10]];
  }
  const cur = label.filter(([, t]) => f >= t - 4).pop() ?? label[0];
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 92, textAlign: 'center', opacity: life(f, dur, 8, 14), textShadow: shadow}}>
      <div style={{fontFamily: F.hi, fontWeight: 700, fontSize: 44, color: C.ink, marginBottom: 16}}>{cur[0]}</div>
      <div style={{display: 'inline-flex', gap: 14, alignItems: 'center', padding: '14px 22px', background: C.panel, border: `1px solid ${C.line}`, borderRadius: 40}}>
        {at.map((t, i) => {
          const p = rise(f, t, 8);
          const coach = i === 12;
          return (
            <div key={i} style={{width: coach ? 40 : 34, height: coach ? 40 : 34, borderRadius: 20, border: `2px solid ${coach ? C.water : C.dim}`, marginLeft: coach ? 14 : 0, position: 'relative'}}>
              <div style={{position: 'absolute', inset: 3, borderRadius: 20, background: coach ? C.water : C.amber, transform: `scale(${p})`}} />
            </div>
          );
        })}
      </div>
      <div style={{fontFamily: F.hi, fontWeight: 300, fontSize: 28, color: C.dim, marginTop: 12}}>12 बच्चे · कोच</div>
    </div>
  );
};

/* ------------------------------------------------------------------ SUMMARY */
export const Summary: React.FC<GP> = ({t0, dur}) => {
  const f = useCurrentFrame();
  const items: [string, string, string][] = [
    ['18', 'दिन', 'अठारह'],
    ['13', 'ज़िंदगियाँ', 'तेरह'],
    ['हज़ारों', 'लोग', 'हज़ारों'],
  ];
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 300, display: 'flex', justifyContent: 'center', gap: 150, opacity: life(f, dur, 1, 14), textShadow: shadow}}>
      {items.map(([n, l, cue]) => {
        const p = rise(f, saidF(t0, 'N49', cue) - 4, 18);
        return (
          <div key={l} style={{textAlign: 'center', opacity: p, transform: `translateY(${(1 - p) * 24}px)`}}>
            <div style={{fontFamily: /\d/.test(n) ? F.lat : F.hi, fontWeight: 700, fontSize: /\d/.test(n) ? 150 : 110, lineHeight: 1.1, color: C.ink}}>{n}</div>
            <div style={{height: 2, width: 140 * p, background: C.amber, margin: '10px auto 12px'}} />
            <div style={{fontFamily: F.hi, fontWeight: 300, fontSize: 48, color: C.dim}}>{l}</div>
          </div>
        );
      })}
    </div>
  );
};

/* ------------------------------------------------------------------ DEDICATION */
export const Dedication: React.FC<GP> = ({t0, dur}) => {
  const f = useCurrentFrame();
  const a = Math.max(0, saidF(t0, 'N50', 'समन') - 10);
  return (
    <div style={{position: 'absolute', left: 1000, right: 60, top: 400, textAlign: 'center', opacity: life(f - a, dur - a, 30, 12), textShadow: shadow}}>
      <div style={{fontFamily: F.hi, fontWeight: 300, fontSize: 40, color: C.dim}}>याद में</div>
      <div style={{fontFamily: F.title, fontSize: 110, color: C.ink, marginTop: 6}}>समन कुनान</div>
      <div style={{height: 1, width: 260, background: C.amber, margin: '22px auto 16px', opacity: 0.8}} />
      <div style={{fontFamily: F.hi, fontWeight: 300, fontSize: 34, color: C.dim}}>6 जुलाई 2018</div>
    </div>
  );
};

/* ------------------------------------------------------------------ CREDITS */
export const Credits: React.FC<GP> = ({dur}) => {
  const f = useCurrentFrame();
  const rows: [string, string][] = [
    ['तथ्य', 'थाई सरकार की ब्रीफ़िंग · BBC · Reuters · AP · The Guardian · गोताखोरों और डॉ. रिचर्ड हैरिस के प्रकाशित विवरण'],
    ['दृश्य', 'सिनेमैटिक पुनर्रचना — चेहरे, गुफा का आकार और कैमरा एंगल कलात्मक व्याख्या हैं'],
    ['3D संसाधन', 'MakeHuman (CC0) · Poly Haven (CC0)'],
    ['संगीत व ध्वनि', 'मूल रचना · FluidR3 GM साउंडफ़ॉन्ट (MIT, Frank Wen)'],
    ['मानचित्र', 'Natural Earth (पब्लिक डोमेन)'],
  ];
  return (
    <AbsoluteFill style={{background: '#000', alignItems: 'center', justifyContent: 'center', opacity: life(f, dur, 12, 18)}}>
      <div style={{width: 1300}}>
        {rows.map(([k, v], i) => (
          <div key={k} style={{display: 'flex', gap: 40, marginBottom: 34, opacity: rise(f, 6 + i * 8, 16)}}>
            <div style={{width: 260, textAlign: 'right', fontFamily: F.hi, fontWeight: 500, fontSize: 32, color: C.amber}}>{k}</div>
            <div style={{flex: 1, fontFamily: F.hi, fontWeight: 300, fontSize: 32, lineHeight: 1.45, color: C.dim}}>{v}</div>
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

export const _said = said;
