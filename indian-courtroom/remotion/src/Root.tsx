import React from 'react';
import {Composition} from 'remotion';
import film from './film.json';
import {Animatic} from './Animatic';
import {Film} from './Film';
const size = {width: 1080, height: 1920, fps: film.fps, durationInFrames: film.frames};
export const Root: React.FC = () => <><Composition id="Film" component={Film} {...size} /><Composition id="Animatic" component={Animatic} {...size} /></>;
