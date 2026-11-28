// 90 s Indian-context reel "Agar Earth ruk jaaye?"
//   npx remotion render src/earth90/index.ts Earth90Silent out/e90.mp4 --muted
import { registerRoot } from "remotion";
import { Earth90Root } from "./Root";

registerRoot(Earth90Root);
