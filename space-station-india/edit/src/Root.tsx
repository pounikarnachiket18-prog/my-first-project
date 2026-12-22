import React from 'react';
import {Composition} from 'remotion';
import {Film} from './Film';
export const Root: React.FC = () => (
  <>
    <Composition id="Film" component={Film} width={1080} height={1920} fps={24} durationInFrames={1896} defaultProps={{audio: 'audio/mix.wav'}} />
    <Composition id="FilmNoVoice" component={Film} width={1080} height={1920} fps={24} durationInFrames={1896} defaultProps={{audio: 'audio/mix_no_voice.wav'}} />
  </>
);
