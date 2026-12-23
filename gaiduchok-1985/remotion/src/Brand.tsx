import {AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

export const RED = '#C0010F';

const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

/** One short appearance in the middle of the film (see BRAND_IN / BRAND_OUT in Film.tsx), never a watermark. */
export const BrandMoment = () => {
  const f = useCurrentFrame();
  const {durationInFrames: d} = useVideoConfig();
  const o = Math.min(interpolate(f, [0, 14], [0, 1], cl), interpolate(f, [d - 14, d], [1, 0], cl));
  const x = interpolate(f, [0, 18], [-40, 0], {...cl, easing: Easing.out(Easing.cubic)});
  return <div style={{opacity: o, transform: `translateX(${x}px)`}}><Lockup /></div>;
};

const Lockup = () => (
  <div style={{position: 'absolute', left: 52, top: 150, height: 104, padding: '0 27px 0 23px', display: 'flex', alignItems: 'center', gap: 18, background: RED, borderRadius: 17, boxShadow: '0 5px 18px rgba(0,0,0,.45)'}}>
    <Img src={staticFile('brand/brain-white.png')} style={{height: 69}} />
    <Img src={staticFile('brand/wordmark-white.png')} style={{height: 31}} />
  </div>
);

export const EndCard = () => {
  const f = useCurrentFrame();
  const {durationInFrames: d} = useVideoConfig();
  const o = interpolate(f, [4, 20], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  return (
    <AbsoluteFill style={{background: RED, alignItems: 'center', justifyContent: 'center'}}>
      <Img src={staticFile('brand/justknowit-white.png')} style={{width: 760, opacity: o, transform: `scale(${interpolate(f, [0, d], [1, 1.03])})`}} />
    </AbsoluteFill>
  );
};
