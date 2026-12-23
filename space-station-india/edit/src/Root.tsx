import timeline from './timeline.json';
import React from 'react';
import {Composition} from 'remotion';
import {Film} from './Film';
export const Root: React.FC = () => (
  <>
    <Composition id="Film" component={Film} width={1080} height={1920} fps={24} durationInFrames={timeline[timeline.length - 1][2] as number} defaultProps={{audio: 'audio/film_mix.wav'}} />
  </>
);
