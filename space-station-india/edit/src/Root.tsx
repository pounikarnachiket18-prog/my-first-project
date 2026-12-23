import React from 'react';
import {Composition} from 'remotion';
import {Film} from './Film';
export const Root: React.FC = () => (
  <>
    <Composition id="Film" component={Film} width={1080} height={1920} fps={24} durationInFrames={1939} defaultProps={{audio: 'audio/film_sfx.wav'}} />
  </>
);
