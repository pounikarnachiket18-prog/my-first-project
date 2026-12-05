// Self-hosted font files (public/debit/fonts) so renders need no network.
import { staticFile } from "remotion";

const FILES = [
 {
  "family": "Fraunces",
  "weight": "700",
  "style": "italic",
  "file": "Fraunces-700i-latin.woff2",
  "range": "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD"
 },
 {
  "family": "Inter",
  "weight": "400",
  "style": "normal",
  "file": "Inter-400-latin.woff2",
  "range": "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD"
 },
 {
  "family": "Inter",
  "weight": "600",
  "style": "normal",
  "file": "Inter-600-latin.woff2",
  "range": "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD"
 },
 {
  "family": "Mukta",
  "weight": "500",
  "style": "normal",
  "file": "Mukta-500-devanagari.woff2",
  "range": "U+0900-097F, U+1CD0-1CF4, U+1CF7-1CF9, U+200C-200D, U+20A8, U+20B9, U+20F0, U+25CC, U+A830-A839, U+A8E0-A8FF, U+11B00-11B0A"
 },
 {
  "family": "Mukta",
  "weight": "500",
  "style": "normal",
  "file": "Mukta-500-latin.woff2",
  "range": "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD"
 },
 {
  "family": "Mukta",
  "weight": "700",
  "style": "normal",
  "file": "Mukta-700-devanagari.woff2",
  "range": "U+0900-097F, U+1CD0-1CF4, U+1CF7-1CF9, U+200C-200D, U+20A8, U+20B9, U+20F0, U+25CC, U+A830-A839, U+A8E0-A8FF, U+11B00-11B0A"
 },
 {
  "family": "Mukta",
  "weight": "700",
  "style": "normal",
  "file": "Mukta-700-latin.woff2",
  "range": "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD"
 },
 {
  "family": "Mukta",
  "weight": "800",
  "style": "normal",
  "file": "Mukta-800-devanagari.woff2",
  "range": "U+0900-097F, U+1CD0-1CF4, U+1CF7-1CF9, U+200C-200D, U+20A8, U+20B9, U+20F0, U+25CC, U+A830-A839, U+A8E0-A8FF, U+11B00-11B0A"
 },
 {
  "family": "Mukta",
  "weight": "800",
  "style": "normal",
  "file": "Mukta-800-latin.woff2",
  "range": "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD"
 },
 {
  "family": "Oswald",
  "weight": "500",
  "style": "normal",
  "file": "Oswald-500-latin.woff2",
  "range": "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD"
 },
 {
  "family": "Oswald",
  "weight": "600",
  "style": "normal",
  "file": "Oswald-600-latin.woff2",
  "range": "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD"
 }
];

let loading: Promise<unknown> | null = null;
export const loadLocalFonts = () => {
  if (!loading) {
    loading = Promise.all(
      FILES.map((f) => {
        const face = new FontFace(f.family, `url(${staticFile("debit/fonts/" + f.file)}) format("woff2")`, {
          weight: f.weight,
          style: f.style,
          unicodeRange: f.range,
        });
        document.fonts.add(face);
        return face.load();
      }),
    );
  }
  return loading;
};

export const HI = "Mukta, sans-serif";
export const OS = "Oswald, sans-serif";
export const FR = "Fraunces, serif";
export const IN = "Inter, sans-serif";
export const MONO = "'JetBrains Mono', 'DejaVu Sans Mono', monospace";
