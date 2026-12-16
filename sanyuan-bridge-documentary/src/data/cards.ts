// Callout cards C1-C14: text and timing from production/REFERENCE_ANALYSIS.md section 5,
// panel positions (left edge of the accent bar, top of the panel) measured on the reference
// at each card's mid-time. Text is the reference's, word for word.
export type CardSpec = {
  id: string;
  title: string;
  sub?: string;
  accent: "blue" | "red";
  in: number; // seconds
  out: number;
  x: number;
  y: number;
  scramble?: number; // seconds of digit scramble
};

export const ACCENT = { blue: "#5FB8D6", red: "#C8402A" };

export const CARDS: CardSpec[] = [
  { id: "C1", title: "1,300 TONNE BRIDGE", sub: "SWAPPED IN 43 HOURS", accent: "blue", in: 0.5, out: 5.9, x: 170, y: 316, scramble: 0.5 },
  { id: "C2", title: "SANYUAN BRIDGE", sub: "BEIJING, 3RD RING ROAD", accent: "blue", in: 6.0, out: 8.5, x: 220, y: 316 },
  { id: "C3", title: "REWIND", accent: "red", in: 8.6, out: 9.8, x: 390, y: 350 },
  { id: "C4", title: "BUILT 1984", sub: "206,000 VEHICLES A DAY", accent: "blue", in: 9.9, out: 14.6, x: 240, y: 316, scramble: 1.6 },
  { id: "C5", title: "A NORMAL REBUILD", sub: "MONTHS OF CLOSURES", accent: "red", in: 15.0, out: 17.9, x: 40, y: 320 },
  { id: "C6", title: "THE NEW DECK", sub: "BUILT BESIDE THE ROAD", accent: "blue", in: 18.9, out: 22.9, x: 270, y: 270 },
  { id: "C7", title: "FRIDAY, 11 PM", sub: "ROAD CLOSED", accent: "red", in: 23.9, out: 26.8, x: 316, y: 304, scramble: 0.4 },
  { id: "C8", title: "2 CARRIERS", sub: "50 M LONG EACH", accent: "blue", in: 27.0, out: 32.8, x: 330, y: 336, scramble: 0.4 },
  { id: "C9", title: "THE OLD DECK CRACKS", accent: "red", in: 35.6, out: 40.3, x: 70, y: 330 },
  { id: "C10", title: "CUT UP WHERE IT STANDS", sub: "PIECES UP TO 139 TONNES", accent: "blue", in: 42.8, out: 47.4, x: 70, y: 240 },
  { id: "C11", title: "6 METRES A MINUTE", accent: "blue", in: 49.9, out: 51.9, x: 176, y: 316, scramble: 0.4 },
  { id: "C12", title: "SET DOWN", sub: "WITHIN 9 MM", accent: "blue", in: 51.9, out: 53.9, x: 350, y: 220 },
  { id: "C13", title: "SUNDAY EVENING", sub: "OPEN AGAIN", accent: "blue", in: 55.8, out: 58.2, x: 244, y: 370 },
  { id: "C14", title: "43 HOURS", sub: "OR MONTHS OF ROADWORKS?", accent: "blue", in: 58.8, out: 62.9, x: 316, y: 450, scramble: 0.5 },
];
