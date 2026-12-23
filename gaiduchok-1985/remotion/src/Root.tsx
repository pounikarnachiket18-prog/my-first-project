import {Composition} from 'remotion';
import {Film} from './Film';
import shots from './shots.json';

export const FPS = 24;
const end = shots[shots.length - 1].t1;

export const Root = () => (
  <Composition id="Gaiduchok" component={Film} width={1080} height={1920} fps={FPS} durationInFrames={Math.round(end * FPS)} defaultProps={{step: 1, audio: 'audio/mix.wav' as string | null, draft: false}} />
);
