// Standalone entry: `npx remotion render src/debit/index.ts DebitCard` (no network fonts needed)
import { registerRoot } from "remotion";
import { DebitRoot } from "./DebitRoot";
registerRoot(DebitRoot);
