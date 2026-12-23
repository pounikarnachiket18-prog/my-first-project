import React from 'react';
import {Composition} from 'remotion';
import film from './film.json';
import {Animatic} from './Animatic';
export const Root: React.FC = () => <Composition id="Animatic" component={Animatic} width={1080} height={1920} fps={film.fps} durationInFrames={film.frames} />;
