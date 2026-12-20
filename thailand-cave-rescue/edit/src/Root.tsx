import React from 'react';
import {Composition} from 'remotion';
import {Doc, TOTAL_FRAMES} from './Doc';
import {FPS, W, H} from './theme';

export const Root: React.FC = () => (
  <>
    <Composition id="Doc" component={Doc} durationInFrames={TOTAL_FRAMES} fps={FPS} width={W} height={H} defaultProps={{captions: true}} />
    <Composition id="DocClean" component={Doc} durationInFrames={TOTAL_FRAMES} fps={FPS} width={W} height={H} defaultProps={{captions: false}} />
  </>
);
