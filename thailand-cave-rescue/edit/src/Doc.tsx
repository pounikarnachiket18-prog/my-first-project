import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Audio, OffthreadVideo, Sequence, continueRender, delayRender, staticFile, useCurrentFrame, interpolate} from 'remotion';
import shotsData from './data/shots.json';
import caps from './data/captions.json';
import avail from './data/avail.json';
import meta from './data/meta.json';
import {C, F, FPS, shadow} from './theme';
import {Card, Counter, DateCard, Lower, Memorial, Tag, GP} from './gfx/basic';
import {MapGfx} from './gfx/map';
import * as S from './gfx/special';

type Shot = {id: string; t0: number; t1: number; kind: string; trans: string; gfx?: string};
const SHOTS = shotsData as Shot[];
const AV = new Set(avail as string[]);
const M = meta as {total: number; audio?: string};

export const TOTAL_FRAMES = Math.ceil(M.total * FPS);

const fr = (s: number) => Math.round(s * FPS);
const transOf = (t: string) => {
  t = t.toLowerCase();
  if (t.includes('fade')) return 'fade';
  if (t.includes('dissolve') || t.includes('time transition') || t.includes('becomes')) return 'dissolve';
  return 'cut';
};
const XF = 14; // dissolve length (frames)

const GFX: Record<string, React.FC<GP>> = {
  TITLE: S.Title, MAP: MapGfx, CARD: Card, LOWER: Lower, TAG: Tag, FLAGS: S.Flags, COUNTER: Counter, DAYS: S.Days,
  DATE: DateCard, SUBS: S.Subs, THREEWAYS: S.ThreeWays, CALENDAR: S.Calendar, MEASURE: S.Measure, O2: S.O2,
  MEMORIAL: Memorial, LETTER: S.Letter, PLAN: S.Plan, TIMER: S.Risk, CLOCK: S.Clock, GRID: S.Grid,
  SUMMARY: S.Summary, DEDICATION: S.Dedication, CREDITS: S.Credits,
};
// per-shot timing overrides for graphics (frames after shot start)
const GFX_DELAY: Record<string, number> = {S09: 18, S10: 14, S17: 40, S31: 4, S43: 70, S47: 2, S39: 2, S40: 0};

const Plate: React.FC<{id: string}> = ({id}) =>
  AV.has(id) ? (
    <OffthreadVideo src={staticFile(`shots/${id}.mp4`)} muted style={{width: '100%', height: '100%'}} />
  ) : (
    <AbsoluteFill style={{background: '#101316', alignItems: 'center', justifyContent: 'center'}}>
      <div style={{fontFamily: F.lat, fontSize: 40, color: '#556', letterSpacing: 8}}>PLATE PENDING · {id}</div>
    </AbsoluteFill>
  );

const ShotLayer: React.FC<{s: Shot; dur: number; fadeIn: number; fadeOut: number; blackIn: number}> = ({s, dur, fadeIn, fadeOut, blackIn}) => {
  const f = useCurrentFrame();
  const op = Math.min(fadeIn ? interpolate(f, [0, fadeIn], [0, 1], {extrapolateRight: 'clamp'}) : 1, 1);
  const black = Math.max(
    fadeOut ? interpolate(f, [dur - fadeOut, dur], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) : 0,
    blackIn ? interpolate(f, [0, blackIn], [1, 0], {extrapolateRight: 'clamp'}) : 0,
  );
  const [tag, arg = ''] = (s.gfx ?? '').split(/:(.*)/s);
  const G = tag ? GFX[tag] : undefined;
  const gfxOnly = s.kind === 'gfx';
  const d = GFX_DELAY[s.id];
  return (
    <AbsoluteFill style={{opacity: op}}>
      {gfxOnly ? null : <Plate id={s.id} />}
      {G ? (
        <Sequence from={fadeIn} layout="none" name={tag}>
          <G t0={s.t0} dur={dur - fadeIn} arg={arg} {...((d !== undefined ? {delay: d} : {}) as object)} />
        </Sequence>
      ) : null}
      {black > 0 ? <AbsoluteFill style={{background: '#000', opacity: black}} /> : null}
    </AbsoluteFill>
  );
};

/** fine animated film grain (new noise seed every frame), overlaid softly on the whole picture */
const Grain: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{pointerEvents: 'none', mixBlendMode: 'overlay', opacity: 0.09}}>
      <svg width="100%" height="100%">
        <filter id={`g${f % 24}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={f % 24} stitchTiles="stitch" />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#g${f % 24})`} />
      </svg>
    </AbsoluteFill>
  );
};

const Captions: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const c = (caps as {start: number; end: number; text: string}[]).find((x) => t >= x.start && t < x.end);
  if (!c) return null;
  const o = Math.min(1, (t - c.start) * 8, (c.end - t) * 8);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, bottom: 64, textAlign: 'center', opacity: o}}>
      <span style={{fontFamily: F.hi, fontWeight: 500, fontSize: 46, lineHeight: 1.35, color: C.ink, textShadow: shadow, padding: '2px 18px 6px', background: 'rgba(0,0,0,0.28)', borderRadius: 6}}>{c.text}</span>
    </div>
  );
};

const FONTS: [string, string, string][] = [
  ['Mukta', 'Mukta-Light.ttf', '300'], ['Mukta', 'Mukta-Medium.ttf', '500'], ['Mukta', 'Mukta-Bold.ttf', '700'],
  ['Tiro', 'TiroDevanagariHindi-Regular.ttf', '400'], ['Inter', 'Inter.ttf', '100 900'], ['NotoDev', 'NotoSansDevanagari.ttf', '100 900'],
];

export const Doc: React.FC<{captions: boolean}> = ({captions}) => {
  const [h] = useState(() => delayRender('fonts'));
  useEffect(() => {
    Promise.all(FONTS.map(([fam, file, w]) => new FontFace(fam, `url(${staticFile('fonts/' + file)})`, {weight: w}).load().then((x) => document.fonts.add(x))))
      .then(() => continueRender(h))
      .catch((e) => { console.error(e); continueRender(h); });
  }, [h]);

  const layers = SHOTS.map((s, i) => {
    const prev = SHOTS[i - 1], next = SHOTS[i + 1];
    const tin = prev ? transOf(prev.trans) : 'fade';
    const tout = transOf(s.trans);
    let from = fr(s.t0), to = next ? fr(next.t0) : TOTAL_FRAMES;
    let fadeIn = 0, blackIn = 0, fadeOut = 0;
    if (tin === 'dissolve') { from -= XF; fadeIn = XF; }
    if (tin === 'fade') blackIn = i === 0 ? 18 : 10;
    if (tout === 'fade') fadeOut = 16;
    if (!next) fadeOut = 0;
    return {s, from, dur: to - from, fadeIn, fadeOut, blackIn};
  });

  return (
    <AbsoluteFill style={{background: '#000'}}>
      {layers.map(({s, from, dur, fadeIn, fadeOut, blackIn}) => (
        <Sequence key={s.id} from={from} durationInFrames={dur} name={s.id}>
          <ShotLayer s={s} dur={dur} fadeIn={fadeIn} fadeOut={fadeOut} blackIn={blackIn} />
        </Sequence>
      ))}
      {/* vignette */}
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 50%, transparent 55%, rgba(0,0,0,0.38) 100%)', pointerEvents: 'none'}} />
      <Grain />
      {captions ? <Captions /> : null}
      {M.audio ? <Audio src={staticFile(M.audio)} /> : null}
    </AbsoluteFill>
  );
};
