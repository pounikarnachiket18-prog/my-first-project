import {Config} from "@remotion/cli/config";
Config.setVideoImageFormat("jpeg");
Config.setJpegQuality(95);
Config.setPixelFormat("yuv420p");
Config.setBrowserExecutable("/opt/pw-browsers/chromium_headless_shell");
