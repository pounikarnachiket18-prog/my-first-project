import React from "react";
import { Composition } from "remotion";
import { ATMScene01, IDENT_FRAMES, SCENE01_FRAMES } from "./Scene01";
import { ATMFilm, FILM_FRAMES, FILM_IDENT } from "./Film";
import { ATMReel, REEL_FRAMES } from "./Reel";

/** Just KnowIt — ATM documentary. Own entry point (local fonts only, no network). */
export const ATMRoot: React.FC = () => (
  <>
    <Composition id="ATM-Reel" component={ATMReel} durationInFrames={REEL_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="ATM-Film" component={ATMFilm} durationInFrames={FILM_FRAMES + FILM_IDENT} fps={30} width={1920} height={1080} />
    <Composition id="ATM-S01-Preview" component={ATMScene01} durationInFrames={SCENE01_FRAMES + IDENT_FRAMES} fps={30} width={1920} height={1080} />
  </>
);
