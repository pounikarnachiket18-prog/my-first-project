import React from "react";
import { Composition } from "remotion";
import { FPS, TOTAL } from "../sms/theme";
import { Film2 } from "./Film2";

export const Root: React.FC = () => <Composition id="SmsReel2" component={Film2} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} />;
