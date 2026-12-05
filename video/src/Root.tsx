import React from "react";
import { Composition, Still } from "remotion";
import { Main } from "./Main";
import { MainMobile } from "./MainMobile";
import { NapoleonHook } from "./NapoleonHook";
import { RailBuffer } from "./railbuffer/RailBuffer";
import { T as RB } from "./railbuffer/timeline";
import { ThumbnailCard } from "./primitives";

// Adjust durationInFrames to match the sum of all your scene Sequences
const TOTAL_FRAMES = 351; // 59 intro + 127 hook + 75 statement + 90 outro (~11.7s @ 30fps)

export const Root: React.FC = () => (
  <>
    <Composition id="RailBuffer" component={RailBuffer} durationInFrames={RB.total} fps={30} width={1080} height={1920} />
    <Composition id="NapoleonHook" component={NapoleonHook} durationInFrames={450} fps={30} width={1920} height={1080} />
    <Composition
      id="Main"
      component={Main}
      durationInFrames={TOTAL_FRAMES}
      fps={30}
      width={1920}
      height={1080}
    />
    <Composition
      id="MainMobile"
      component={MainMobile}
      durationInFrames={TOTAL_FRAMES}
      fps={30}
      width={1080}
      height={1920}
    />
    <Still id="Thumb16x9" component={ThumbnailCard} width={1920} height={1080} />
    <Still id="Thumb9x16" component={ThumbnailCard} width={1080} height={1920} />
  </>
);
