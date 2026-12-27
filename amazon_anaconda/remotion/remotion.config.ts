import {Config} from '@remotion/cli/config';
Config.setBrowserExecutable(process.env.REMOTION_BROWSER ?? null);
Config.setVideoImageFormat('png');
Config.setConcurrency(4);
