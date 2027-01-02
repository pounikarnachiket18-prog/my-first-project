import React from "react";
import { AbsoluteFill, Audio, Easing, Img, OffthreadVideo, Sequence, continueRender, delayRender, interpolate, staticFile, useCurrentFrame } from "remotion";
import cuts from "./cuts.json";
import track from "./track.json";

/** Overlay for the Blender master rendered in ../tirupati/blender. Props: clean=true renders the film with no text. */
export const TOTAL = cuts.total;
const S = (id: string) => cuts.shots.find((s) => s.id === id)!;
const f = (p: string) => staticFile(`tirupati/${p}`);
const wait = delayRender("fonts");
Promise.all(
  ([["Mukta", "Mukta-Bold.ttf", "700"], ["Mukta", "Mukta-Medium.ttf", "500"], ["NotoTelugu", "NotoSansTelugu-Bold.ttf", "700"]] as const).map(([n, u, w]) =>
    new FontFace(n, `url(${f(u)})`, { weight: w }).load().then((x) => document.fonts.add(x)),
  ),
).then(() => continueRender(wait));

const GOLD = "#FFC94A";
const ease = Easing.bezier(0.16, 1, 0.3, 1);
const vis = (t: number, len: number, i = 12, o = 10) => Math.min(interpolate(t, [0, i], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease }), interpolate(t, [len - o, len], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));

const Tag: React.FC<{ en: string; te?: string; sub?: string; len: number }> = ({ en, te, sub, len }) => {
  const t = useCurrentFrame();
  const v = vis(t, len);
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "flex-end", paddingBottom: 400 }}>
      <div style={{ opacity: v, transform: `translateY(${(1 - v) * 34}px)`, background: "rgba(14,12,10,.66)", borderRadius: 26, padding: "18px 42px 20px", textAlign: "center", boxShadow: "0 10px 40px rgba(0,0,0,.28)", borderBottom: `4px solid ${GOLD}` }}>
        {te ? <div style={{ fontFamily: "NotoTelugu", fontSize: 32, color: GOLD, lineHeight: 1.45 }}>{te}</div> : null}
        <div style={{ fontFamily: "Mukta", fontWeight: 700, fontSize: 62, color: "#fff", lineHeight: 1.08, whiteSpace: "nowrap" }}>{en}</div>
        {sub ? <div style={{ fontFamily: "Mukta", fontWeight: 500, fontSize: 35, color: "rgba(255,255,255,.88)", lineHeight: 1.25, marginTop: 2 }}>{sub}</div> : null}
      </div>
    </AbsoluteFill>
  );
};

const Title: React.FC<{ len: number }> = ({ len }) => {
  const t = useCurrentFrame();
  const v = vis(t, len, 24, 14);
  return (
    <AbsoluteFill style={{ alignItems: "center", paddingTop: 300, opacity: v }}>
      <div style={{ textAlign: "center", transform: `translateY(${(1 - v) * 24}px)`, textShadow: "0 3px 26px rgba(40,20,5,.55)" }}>
        <div style={{ fontFamily: "Mukta", fontWeight: 500, fontSize: 46, color: "#fff", letterSpacing: interpolate(t, [0, len], [4, 9]) }}>The Journey to</div>
        <div style={{ fontFamily: "Mukta", fontWeight: 700, fontSize: 118, color: "#fff", lineHeight: 1.0 }}>Tirupati <span style={{ color: GOLD }}>Balaji</span></div>
      </div>
    </AbsoluteFill>
  );
};

type P = [number, number][];
const MapLabel: React.FC<{ pts: P; en: string; te?: string; at: number; len: number; big?: boolean; dy?: number }> = ({ pts, en, te, at, len, big, dy = -96 }) => {
  const t = useCurrentFrame();
  const v = vis(t - at, len - at, 12, 6);
  const [x, y] = pts[Math.min(t, pts.length - 1)];
  if (t < at || x < 0 || x > 1 || y > 0.98) return null;
  const edge = Math.min(1, (1 - x) / 0.05, x / 0.05, (0.98 - y) / 0.05);
  const px = x * 1080, py = y * 1920;
  const lx = Math.min(Math.max(px, 190), 890);
  return (
    <AbsoluteFill style={{ opacity: v * edge }}>
      <svg width={1080} height={1920} style={{ position: "absolute" }}>
        <line x1={px} y1={py} x2={lx} y2={py + dy * v} stroke="#fff" strokeWidth={3} />
        <circle cx={px} cy={py} r={big ? 13 : 9} fill={GOLD} stroke="#fff" strokeWidth={4} />
      </svg>
      <div style={{ position: "absolute", left: lx, top: py + dy * v, transform: "translate(-50%,-100%)", background: "rgba(14,12,10,.72)", borderRadius: 16, padding: "6px 22px 8px", textAlign: "center", whiteSpace: "nowrap" }}>
        {te ? <div style={{ fontFamily: "NotoTelugu", fontSize: 24, color: GOLD, lineHeight: 1.4 }}>{te}</div> : null}
        <div style={{ fontFamily: "Mukta", fontWeight: 700, fontSize: big ? 50 : 40, color: "#fff", lineHeight: 1.05 }}>{en}</div>
      </div>
    </AbsoluteFill>
  );
};
const HILLS = ["Seshadri", "Neeladri", "Garudadri", "Anjanadri", "Vrushabhadri", "Narayanadri", "Venkatadri"];
const MapLayer: React.FC<{ len: number }> = ({ len }) => {
  const t = useCurrentFrame();
  const T = track as unknown as Record<string, P>;
  return (
    <>
      <MapLabel pts={T.tirupati} en="Tirupati" te="తిరుపతి" at={34} len={len} />
      <MapLabel pts={T.alipiri} en="Alipiri" te="అలిపిరి" at={46} len={len} dy={-120} />
      <MapLabel pts={T.tirumala} en="Tirumala" te="తిరుమల" at={70} len={len} big dy={-130} />
      <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 300, opacity: vis(t - 84, len - 84, 12, 6) * (t > 84 ? 1 : 0) }}>
        <div style={{ background: "rgba(14,12,10,.66)", borderRadius: 24, padding: "16px 34px 18px", textAlign: "center", width: 900 }}>
          <div style={{ fontFamily: "Mukta", fontWeight: 700, fontSize: 44, color: GOLD, lineHeight: 1.1 }}>Seven Hills of Seshachalam</div>
          <div style={{ fontFamily: "Mukta", fontWeight: 500, fontSize: 33, lineHeight: 1.32, color: "#fff" }}>
            {HILLS.map((h, i) => <span key={h} style={{ opacity: vis(t - 88 - i * 4, 999, 8), color: i === 6 ? GOLD : "#fff" }}>{h}{i < 6 ? "  •  " : ""}</span>)}
          </div>
        </div>
      </AbsoluteFill>
    </>
  );
};

/** Height gauge for the ghat road. Heights come from the elevation model: Alipiri 203 m, temple 854 m. */
const LOW = 670, HIGH = 2800;
const Gauge: React.FC<{ len: number }> = ({ len }) => {
  const t = useCurrentFrame();
  const v = vis(t, len, 14, 10);
  const k = interpolate(t, [10, len - 22], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
  const X = 948, Y0 = 1260, Y1 = 470, y = Y0 + (Y1 - Y0) * k;
  const pill = (top: number, a: string, b: string, o = 1, hot = false) => (
    <div style={{ position: "absolute", right: 1080 - X + 44, top, transform: "translateY(-50%)", opacity: o, background: hot ? GOLD : "rgba(14,12,10,.72)", color: hot ? "#1c1206" : "#fff", borderRadius: 16, padding: "8px 22px 9px", textAlign: "center", fontFamily: "Mukta", whiteSpace: "nowrap", lineHeight: 1.15 }}>
      {a ? <div style={{ fontWeight: 500, fontSize: 32 }}>{a}</div> : null}
      <div style={{ fontWeight: 700, fontSize: 42 }}>{b}</div>
    </div>
  );
  const mid = Math.min(interpolate(k, [0.1, 0.17], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }), interpolate(k, [0.84, 0.9], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  return (
    <AbsoluteFill style={{ opacity: v }}>
      <svg width={1080} height={1920} style={{ position: "absolute" }}>
        <line x1={X} x2={X} y1={Y0} y2={Y1} stroke="rgba(255,255,255,.6)" strokeWidth={4} />
        {Array.from({ length: 21 }, (_, i) => <line key={i} x1={X} x2={X + (i % 5 ? 14 : 26)} y1={Y0 + ((Y1 - Y0) * i) / 20} y2={Y0 + ((Y1 - Y0) * i) / 20} stroke="rgba(255,255,255,.75)" strokeWidth={3} />)}
        <line x1={X} x2={X} y1={Y0} y2={y} stroke={GOLD} strokeWidth={8} strokeLinecap="round" />
        <circle cx={X} cy={Y0} r={10} fill={GOLD} /><circle cx={X} cy={y} r={15} fill="#fff" stroke={GOLD} strokeWidth={6} />
      </svg>
      {pill(Y0, "Alipiri", `${LOW} ft`)}
      {pill(y, "", `${(Math.round((LOW + (HIGH - LOW) * k) / 10) * 10).toLocaleString("en-US")} ft`, mid, true)}
      {pill(Y1, "Tirumala", `${HIGH.toLocaleString("en-US")} ft`, interpolate(k, [0.9, 0.97], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }))}
    </AbsoluteFill>
  );
};

type T_ = { s: string; a: number; b: number; en: string; te?: string; sub?: string };
const TAGS: T_[] = [
  { s: "s02", a: 14, b: 78, en: "Alipiri", te: "అలిపిరి", sub: "Where the climb begins" },
  { s: "s03", a: 12, b: 124, en: "Alipiri Footpath", sub: "About 3,550 steps to Tirumala" },
  { s: "s05", a: 14, b: 126, en: "Gali Gopuram", te: "గాలి గోపురం", sub: "The gateway on the ridge" },
  { s: "sc", a: 10, b: 62, en: "Alipiri Check Post", te: "అలిపిరి తనిఖీ కేంద్రం", sub: "Every vehicle and bag is checked here" },
  { s: "mk", a: 10, b: 92, en: "Festival Market", te: "ఉత్సవ సంత", sub: "Artist's depiction" },
  { s: "sq", a: 8, b: 74, en: "The Darshan Queue", te: "దర్శనం క్యూ", sub: "Waiting for one glimpse" },
  { s: "sqd", a: 62, b: 150, en: "Vaikuntam Queue Complex", te: "వైకుంఠం క్యూ కాంప్లెక్స్", sub: "Artist's depiction" },
  { s: "gt", a: 8, b: 84, en: "The Sun in the Gopuram", te: "గోపురంలో సూర్యుడు", sub: "Artist's depiction" },
  { s: "gn", a: 66, b: 160, en: "Tirupati at Night", te: "రాత్రి తిరుపతి", sub: "At the foot of the seven hills" },
  { s: "sp", a: 8, b: 74, en: "Govinda! Govinda!", te: "గోవిందా! గోవిందా!", sub: "Pilgrims from every corner of India" },
  { s: "s06", a: 22, b: 206, en: "Tirumala Ghat Road", sub: "Hairpin by hairpin to the top" },
  { s: "s07", a: 16, b: 112, en: "Seshachalam Hills", te: "శేషాచలం", sub: "Eastern Ghats, Andhra Pradesh" },
  { s: "s08", a: 14, b: 112, en: "Mokalla Parvatham", te: "మోకాళ్ళ పర్వతం", sub: "The final steep climb" },
  { s: "s10", a: 34, b: 176, en: "Akasa Ganga", te: "ఆకాశ గంగ", sub: "Sacred waterfall of Tirumala" },
  { s: "s10b", a: 8, b: 74, en: "Papavinasanam", te: "పాపవినాశనం", sub: "Sacred bathing spouts" },
  { s: "s11", a: 6, b: 62, en: "Silathoranam", te: "శిలాతోరణం", sub: "Natural rock arch" },
  { s: "s11", a: 92, b: 178, en: "Tirumala", te: "తిరుమల", sub: "On Venkatadri, the seventh hill" },
  { s: "sm", a: 16, b: 82, en: "Kalyanakatta", te: "కళ్యాణకట్ట", sub: "Mundan, an offering of hair" },
  { s: "sl", a: 50, b: 128, en: "Srivari Laddu", te: "శ్రీవారి లడ్డు", sub: "The famous prasadam of Tirumala" },
  { s: "sd", a: 56, b: 134, en: "Mahaprasadam", te: "మహాప్రసాదం", sub: "Free Annaprasadam for every pilgrim" },
  { s: "si2", a: 128, b: 222, en: "Sri Venkateswara Swami", te: "శ్రీ వేంకటేశ్వర స్వామి", sub: "Artist's depiction" },
  { s: "sn1", a: 28, b: 120, en: "Tirumala by Night", te: "రాత్రి వేళ తిరుమల", sub: "The town and Swami Pushkarini after dark" },
  { s: "s12a", a: 6, b: 78, en: "Swami Pushkarini", te: "స్వామి పుష్కరిణి", sub: "The temple tank" },
  { s: "s13c", a: 8, b: 88, en: "Ananda Nilayam", te: "ఆనంద నిలయం", sub: "The golden Vimana" },
  { s: "s13", a: 66, b: 152, en: "Sri Venkateswara Temple", te: "శ్రీ వేంకటేశ్వర స్వామి ఆలయం", sub: "Tirumala" },
];

export const TirupatiBalaji: React.FC<{ clean?: boolean }> = ({ clean = false }) => {
  const t = useCurrentFrame();
  const end = TOTAL - 78;
  const k = interpolate(t, [end, end + 22], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <OffthreadVideo src={f("master.mp4")} muted />
      <Audio src={f("soundtrack.wav")} />
      {clean ? null : (
        <>
          <AbsoluteFill style={{ background: "linear-gradient(180deg,rgba(0,0,0,.26) 0%,rgba(0,0,0,0) 13%)" }} />
          <Sequence from={14} durationInFrames={118}><Title len={118} /></Sequence>
          {TAGS.map((g) => <Sequence key={g.en} from={S(g.s).from + g.a} durationInFrames={g.b - g.a}><Tag {...g} len={g.b - g.a} /></Sequence>)}
          <Sequence from={S("s06b").from} durationInFrames={S("s06b").len}><Gauge len={S("s06b").len} /></Sequence>
          <Sequence from={S("s09").from} durationInFrames={S("s09").len}><MapLayer len={S("s09").len} /></Sequence>
          <AbsoluteFill style={{ background: `linear-gradient(180deg,rgba(10,6,2,${0.7 * k}) 0%,rgba(10,6,2,${0.28 * k}) 42%,rgba(10,6,2,${0.1 * k}) 100%)` }} />
          <AbsoluteFill style={{ alignItems: "center", paddingTop: 250, opacity: k }}>
            <div style={{ fontFamily: "NotoTelugu", fontSize: 76, color: GOLD, lineHeight: 1.5, textShadow: "0 3px 24px rgba(0,0,0,.6)" }}>గోవిందా గోవింద</div>
            <div style={{ fontFamily: "Mukta", fontWeight: 700, fontSize: 60, color: "#fff", textShadow: "0 3px 24px rgba(0,0,0,.6)" }}>Om Namo Venkatesaya</div>
          </AbsoluteFill>
          <Img src={f("justknowit-white.png")} style={{ position: "absolute", top: 92, left: 540 - 125, width: 250, opacity: 0.94, filter: "drop-shadow(0 2px 8px rgba(0,0,0,.45))" }} />
        </>
      )}
    </AbsoluteFill>
  );
};
