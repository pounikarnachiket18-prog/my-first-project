// Prints the cut as the voice timing makes it:  node --experimental-strip-types scripts/print-timeline.mts
import {TIMELINE, SCHEDULE, TOTAL_S} from "../src/data/timing";
const mmss = (s: number) => `${Math.floor(s / 60)}:${(s % 60).toFixed(1).padStart(4, "0")}`;
for (const s of TIMELINE) {
  const v = SCHEDULE.filter((b) => b.start >= s.from && b.start < s.to).map((b) => `${b.id} ${mmss(b.start)}-${mmss(b.start + b.dur)}`);
  console.log(s.id.padEnd(4), mmss(s.from), "→", mmss(s.to), `(${(s.to - s.from).toFixed(1)}s)`, v.join("  "));
}
console.log("TOTAL", mmss(TOTAL_S));
