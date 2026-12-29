import React from 'react';
import {Composition, Still} from 'remotion';
import film from './film.json';
import story from './story.json';
import {Animatic} from './Animatic';
import {Film} from './Film';
import {Story, StoryCover} from './Story';
const size = {width: 1080, height: 1920, fps: film.fps, durationInFrames: film.frames};
export const Root: React.FC = () => <><Composition id="Film" component={Film} {...size} /><Composition id="Animatic" component={Animatic} {...size} /><Composition id="Story" component={Story} {...size} durationInFrames={story.frames} /><Still id="StoryCover" component={StoryCover} width={1080} height={1920} /></>;
