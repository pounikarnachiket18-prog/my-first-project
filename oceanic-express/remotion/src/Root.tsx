import React from 'react';
import {Composition} from 'remotion';
import {Film} from './Film';
// 2,136 frames at 30 fps = the reference picture length exactly.
export const Root: React.FC = () => <Composition id="Film" component={Film} durationInFrames={2136} fps={30} width={1080} height={1920} />;
