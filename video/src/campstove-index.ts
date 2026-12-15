import { registerRoot } from "remotion";
import { CampStoveRoot } from "./CampStoveRoot";

// Separate entry point so this reel renders without the other compositions' web fonts.
registerRoot(CampStoveRoot);
