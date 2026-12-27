import React from 'react';
import {Composition} from 'remotion';
import {Film} from './Film';
import edl from './edl.json';
export const Root: React.FC = () => (
  <Composition id="AmazonAnaconda" component={Film} durationInFrames={edl[edl.length - 1].to} fps={30} width={1080} height={1920} />
);
