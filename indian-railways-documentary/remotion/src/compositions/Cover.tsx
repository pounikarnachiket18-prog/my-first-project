import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { Logo } from "../components/Overlays";
import { K, Typed } from "../components/Kinetic";
import { loadFonts } from "../theme";

/** 9:16 cover / first frame for YouTube Shorts: the hook over the box + passing Vande Bharat. */
export const Cover: React.FC = () => {
  loadFonts();
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Img src={staticFile("renders/sh01/0230.jpg")} style={{ width: 1080, height: 1920, objectFit: "cover" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.72) 0%, rgba(0,0,0,0.35) 34%, rgba(0,0,0,0) 52%)" }} />
      <Typed lines={[[{ t: "कभी ये " }, { t: "box", hl: "circle" }], [{ t: "notice", hl: "box" }, { t: " किया?" }]]} start={-2000} cursorUntil={-1} y={300} size={130} color="#fff" shadow />
      <div style={{ position: "absolute", top: 640, left: 0, right: 0, textAlign: "center", fontFamily: K.font, fontWeight: 800, fontSize: 60, color: "#fff", textShadow: "0 4px 18px rgba(0,0,0,0.7)" }}>
        मामूली डिब्बा <span style={{ color: K.red }}>नहीं</span>, boss!
      </div>
      <Logo />
    </AbsoluteFill>
  );
};
