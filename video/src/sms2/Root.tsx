import React from "react";
import { Composition } from "remotion";
import { FPS } from "../sms/theme";
import { FILM_LEN } from "./brand";
import { Film2 } from "./Film2";

export const Root: React.FC = () => <Composition id="SmsReel2" component={Film2} durationInFrames={FILM_LEN} fps={FPS} width={1080} height={1920} defaultProps={{ captions: true }} />;
