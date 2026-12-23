import {AbsoluteFill, Audio, Easing, Img, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import shots from './shots.json';

export type FilmProps = {
  /** Frame step on disk: 1 = final (24 fps), 2 = draft (12 fps). */
  step: number;
  /** Mixed soundtrack inside public/, or null for silent. */
  audio: string | null;
  draft: boolean;
};

const Frames = ({id, step}: {id: string; step: number}) => {
  const f = Math.floor(useCurrentFrame() / step) * step;
  return <Img src={staticFile(`shots/${id}/${String(f).padStart(4, '0')}.png`)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />;
};

const Shot = ({id, step, len, over}: {id: string; step: number; len: number; over: number}) => {
  const f = useCurrentFrame();
  const opacity = over ? interpolate(f, [len - 1, len + over], [1, 0], {easing: Easing.inOut(Easing.sin), extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) : 1;
  return (
    <AbsoluteFill style={{opacity}}>
      <Frames id={id} step={step} />
    </AbsoluteFill>
  );
};

/** The picture ends on a hard cut to black. No logo, title or watermark: the brand lives on a shop sign inside the town. */
export const Film = ({step, audio}: FilmProps) => {
  const {fps} = useVideoConfig();
  const list = shots.filter((s) => s.id !== 'END');
  return (
    <AbsoluteFill style={{background: 'black'}}>
      {[...list].reverse().map((s) => {
        const from = Math.round(s.t0 * fps);
        const len = Math.round(s.t1 * fps) - from;
        const over = s.x; // every shot dissolves into the next
        return (
          <Sequence key={s.id} name={`${s.id} ${s.title}`} from={from} durationInFrames={len + over}>
            <Shot id={s.id} step={step} len={len} over={over} />
          </Sequence>
        );
      })}
      {audio ? <Audio src={staticFile(audio)} /> : null}
    </AbsoluteFill>
  );
};
