import {AbsoluteFill, Img, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import shots from './shots.json';

const Frames = ({id}: {id: string}) => {
  const f = useCurrentFrame();
  return <Img src={staticFile(`shots/${id}/${String(f).padStart(4, '0')}.png`)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />;
};

const Slate = ({id, title}: {id: string; title: string}) => (
  <AbsoluteFill style={{background: '#15181a', color: '#b9b2a2', alignItems: 'center', justifyContent: 'center', textAlign: 'center', fontFamily: 'sans-serif', padding: 90}}>
    <div style={{fontSize: 150, fontWeight: 700}}>{id}</div>
    <div style={{fontSize: 50}}>{title}</div>
    <div style={{fontSize: 32, marginTop: 30, opacity: 0.6}}>not rendered yet</div>
  </AbsoluteFill>
);

/** `ready` lists the shot ids whose graded frames exist in public/shots. */
export const Film = ({ready}: {ready: string[]}) => {
  const {fps} = useVideoConfig();
  return (
    <AbsoluteFill style={{background: 'black'}}>
      {shots.filter((s) => s.id !== 'END').map((s) => {
        const from = Math.round(s.t0 * fps);
        return (
          <Sequence key={s.id} name={`${s.id} ${s.title}`} from={from} durationInFrames={Math.round(s.t1 * fps) - from}>
            {ready.includes(s.id) ? <Frames id={s.id} /> : <Slate id={s.id} title={s.title} />}
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
