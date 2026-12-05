// JUST KNOW IT brand mark, shared by the train livery (canvas) and the
// on-screen bug / outro (SVG). Stand-in drawn from the channel's logo
// description (white brain icon + "Just KnowIt" wordmark on red #C0010F);
// swap BRAIN_PATHS / drawBrandLogo for the real artwork when it is supplied.
export const BRAND_RED = "#C0010F";

/** brain glyph in a 100×100 box, stroked (outline, central fissure, gyri) */
export const BRAIN_PATHS = [
  "M50 14 C38 7 21 11 18 25 C7 28 3 41 10 50 C3 60 9 75 22 74 C26 85 41 89 50 81 C59 89 74 85 78 74 C91 75 97 60 90 50 C97 41 93 28 82 25 C79 11 62 7 50 14 Z",
  "M50 14 L50 81",
  "M30 29 C37 33 37 42 29 46",
  "M23 57 C32 54 39 60 36 69",
  "M70 29 C63 33 63 42 71 46",
  "M77 57 C68 54 61 60 64 69",
  "M40 19 C45 25 43 32 37 35",
  "M60 19 C55 25 57 32 63 35",
];

/**
 * Draw the logo badge (red rounded plate, brain icon, wordmark) on a 2D canvas.
 * (x, y) top-left, h = plate height; returns the plate width.
 */
export const drawBrandLogo = (g: CanvasRenderingContext2D, x: number, y: number, h: number, font: string, opts: { plate?: boolean; alpha?: number } = {}) => {
  const { plate = true, alpha = 1 } = opts;
  g.save();
  g.globalAlpha = alpha;
  const fs = h * 0.5;
  g.font = `600 ${fs}px ${font}`;
  const text = "Just KnowIt";
  const tw = g.measureText(text).width;
  const pad = h * 0.22;
  const icon = h * 0.72;
  const w = pad + icon + h * 0.16 + tw + pad * 1.2;
  if (plate) {
    const r = h * 0.16;
    g.fillStyle = BRAND_RED;
    g.beginPath();
    g.moveTo(x + r, y);
    g.arcTo(x + w, y, x + w, y + h, r);
    g.arcTo(x + w, y + h, x, y + h, r);
    g.arcTo(x, y + h, x, y, r);
    g.arcTo(x, y, x + w, y, r);
    g.closePath();
    g.fill();
    // thin cream keyline so it reads as an applied decal
    g.strokeStyle = "rgba(255,240,220,0.85)";
    g.lineWidth = Math.max(2, h * 0.025);
    g.stroke();
  }
  // brain icon
  g.save();
  g.translate(x + pad, y + (h - icon) / 2);
  g.scale(icon / 100, icon / 100);
  g.strokeStyle = "#ffffff";
  g.lineWidth = 6.5;
  g.lineCap = "round";
  g.lineJoin = "round";
  for (const p of BRAIN_PATHS) g.stroke(new Path2D(p));
  g.restore();
  // wordmark
  g.fillStyle = "#ffffff";
  g.textAlign = "left";
  g.textBaseline = "middle";
  g.fillText("Just Know", x + pad + icon + h * 0.16, y + h * 0.53);
  const jw = g.measureText("Just Know").width;
  g.font = `700 ${fs}px ${font}`;
  g.fillText("It", x + pad + icon + h * 0.16 + jw, y + h * 0.53);
  g.restore();
  return w;
};
