import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { COL, Cat, SANS, SEG } from "../sms/theme";

// The user's script, word for word, split by scene.
const LINES: [keyof typeof SEG, string][] = [
  ["hook", "Aapke phone par aane wale SMS ke peeche chhupe in letters ka matlab jaante ho?"],
  [
    "inbox",
    "Kabhi aapne notice kiya hai ki jab bhi aapke phone par bank ya kisi company ka message aata hai, toh sender ke naam ke aage kuch letters likhe hote hain?",
  ],
  ["tiles", "Jaise G, P, S ya T."],
  ["question", "Lekin kya aapko pata hai inka matlab kya hota hai?"],
  ["anatomy", "Actually, India mein SMS sender IDs ke aakhir mein aane wale ye letters message ki category batate hain."],
  [
    "G",
    "Sabse pehle hai G, yaani Government. Agar kisi government department ki taraf se message aata hai, toh sender ID ke end mein G ho sakta hai.",
  ],
  ["P", "Doosra hai P, yaani Promotional. Jaise shopping offers, discounts, cashback aur marketing messages."],
  [
    "S",
    "Teesra hai S, yaani Service. Ismein aate hain service-related updates, jaise appointment reminders, delivery updates aur customer service notifications.",
  ],
  ["T", "Aur aakhri hai T, yaani Transactional. Jaise bank transaction alerts, OTP aur payment-related messages."],
  ["recap", "Toh agli baar jab bhi aapke phone par koi SMS aaye, toh sender ID ke aakhir mein likhe in letters ko zaroor notice karna."],
  [
    "warning",
    "Aur haan, sirf sender ID dekhkar kisi message ko genuine mat samajhna. Suspicious links aur OTP requests se hamesha savdhaan rehna.",
  ],
  ["cta", "Ab ye information apne friends aur family ke saath share karo, kyunki ye chhoti si information unhe bhi kaam aa sakti hai."],
];

type Word = { w: string; s: number; e: number };
type Chunk = { words: Word[]; s: number; e: number };

const chunkWords = (words: string[]) => {
  const out: string[][] = [];
  let cur: string[] = [];
  for (const w of words) {
    cur.push(w);
    const punct = /[,.?]$/.test(w);
    if (cur.length >= 6 || (punct && cur.length >= 3)) {
      out.push(cur);
      cur = [];
    }
  }
  if (cur.length) {
    if (cur.length <= 2 && out.length) out[out.length - 1].push(...cur);
    else out.push(cur);
  }
  return out;
};

const buildChunks = (): Chunk[] => {
  const all: Chunk[] = [];
  for (const [key, text] of LINES) {
    let [a, b] = SEG[key] as readonly [number, number];
    if (key === "cta") b = 2205;
    a += 4;
    b -= 4;
    const groups = chunkWords(text.split(" "));
    const weight = (ws: string[]) => ws.join(" ").length + 6;
    const total = groups.reduce((t, g) => t + weight(g), 0);
    let t = a;
    for (const g of groups) {
      const dur = ((b - a) * weight(g)) / total;
      const wt = g.reduce((x, w) => x + w.length + 2, 0);
      let ws = t;
      const words = g.map((w) => {
        const d = (dur * 0.8 * (w.length + 2)) / wt;
        const r = { w, s: ws, e: ws + d };
        ws += d;
        return r;
      });
      all.push({ words, s: t, e: t + dur });
      t += dur;
    }
  }
  return all;
};

const CHUNKS = buildChunks();

const letterColor = (w: string) => {
  const bare = w.replace(/[,.?]/g, "");
  return bare.length === 1 && "GPST".includes(bare) ? COL[bare as Cat] : null;
};

export const Captions: React.FC = () => {
  const f = useCurrentFrame();
  const c = CHUNKS.find((k) => f >= k.s && f < k.e);
  if (!c) return null;
  const local = f - c.s;
  const op = interpolate(local, [0, 4], [0, 1], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center" }}>
      <div
        style={{
          position: "absolute",
          top: 1462,
          width: 980,
          textAlign: "center",
          fontFamily: SANS,
          fontWeight: 700,
          fontSize: 58,
          lineHeight: 1.28,
          opacity: op,
          transform: `translateY(${(1 - op) * 10}px)`,
        }}
      >
        {c.words.map((w, i) => {
          const active = f >= w.s;
          const lc = letterColor(w.w);
          return (
            <span
              key={i}
              style={{
                color: lc ?? (active ? "#FFFFFF" : "rgba(255,255,255,0.55)"),
                textShadow: "0 2px 4px rgba(0,0,0,.9), 0 0 18px rgba(0,0,0,.85)" + (lc ? `, 0 0 20px ${lc}` : ""),
                fontWeight: lc ? 900 : 700,
              }}
            >
              {w.w}
              {i < c.words.length - 1 ? " " : ""}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
