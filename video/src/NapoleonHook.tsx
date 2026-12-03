import React from "react";
import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from "remotion";

const gold = "#d5b477";
const ink = "#101114";

export const NapoleonHook: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const fade = (a:number,b:number) => interpolate(f,[a,b],[0,1],{extrapolateLeft:"clamp",extrapolateRight:"clamp"});
  const zoom = interpolate(f,[0,42,85,149],[1.08,1.18,1.02,1.12],{extrapolateRight:"clamp"});
  const mapIn = fade(38,62);
  const crack = fade(111,128);
  const titleIn = fade(8,25);
  const dust = Array.from({length:34},(_,i)=>({left:(i*37)%100,top:(i*19)%100,size:1+(i%3)}));
  return <AbsoluteFill style={{background:ink,color:"#f2eadb",fontFamily:"Georgia,serif",overflow:"hidden"}}>
    <AbsoluteFill style={{opacity:1-titleIn*.25,transform:`scale(${zoom})`,background:"radial-gradient(ellipse at 52% 38%, #5c4937 0%, #25201d 34%, #0b0d10 78%)"}}>
      <div style={{position:"absolute",inset:0,background:"linear-gradient(90deg,rgba(0,0,0,.76),transparent 48%,rgba(0,0,0,.45))"}}/>
      <div style={{position:"absolute",left:"54%",top:"8%",width:"37%",height:"96%",borderRadius:"48% 48% 12% 12%",background:"linear-gradient(110deg,#171719,#b29a78 28%,#41362c 52%,#090a0c 78%)",filter:"blur(1px)",clipPath:"polygon(25% 0,75% 0,100% 28%,85% 100%,10% 100%,0 28%)",opacity:.82}}/>
      <div style={{position:"absolute",left:"57%",top:"12%",width:"29%",height:"48%",borderRadius:"48% 48% 40% 40%",background:"radial-gradient(ellipse at 45% 35%,#d0b18b,#6d5542 48%,#1a1715 76%)",boxShadow:"0 0 70px #c49b6340"}}/>
      <div style={{position:"absolute",left:"62%",top:"28%",width:"19%",height:"4px",background:"#17100c",boxShadow:"0 0 10px #d4b88b",transform:"rotate(-2deg)"}}/>
      <div style={{position:"absolute",left:"68%",top:"31%",width:"3px",height:"3px",borderRadius:"50%",background:"#090909",boxShadow:"0 0 8px #e4c99a"}}/>
      <div style={{position:"absolute",left:"60%",top:"53%",width:"28%",height:"20%",background:"linear-gradient(120deg,#171719,#6d1e1c,#171719)",clipPath:"polygon(0 0,100% 10%,80% 100%,18% 86%)"}}/>
      <div style={{position:"absolute",left:"6%",top:"16%",fontFamily:"Arial,sans-serif",fontSize:18,letterSpacing:7,color:gold}}>THE NAPOLEON STORY</div>
      <div style={{position:"absolute",left:"6%",top:"30%",width:"49%",fontSize:70,lineHeight:.98,fontWeight:700,letterSpacing:-2,opacity:titleIn,transform:`translateY(${(1-titleIn)*24}px)`}}>ONE MAN.<br/>ALL OF<br/><span style={{color:gold,fontStyle:"italic"}}>EUROPE.</span></div>
      <div style={{position:"absolute",left:"6%",bottom:"13%",width:90,height:2,background:gold,transformOrigin:"left",transform:`scaleX(${fade(24,42)})`}}/>
    </AbsoluteFill>
    <AbsoluteFill style={{opacity:mapIn,background:"radial-gradient(ellipse at center,#34302a,#101114 72%)"}}>
      <div style={{position:"absolute",inset:0,backgroundImage:"linear-gradient(#d5b47714 1px,transparent 1px),linear-gradient(90deg,#d5b47714 1px,transparent 1px)",backgroundSize:"64px 64px"}}/>
      <div style={{position:"absolute",left:"14%",top:"10%",fontFamily:"Arial,sans-serif",fontSize:18,letterSpacing:6,color:gold}}>EUROPE · 1812</div>
      <svg viewBox="0 0 1000 650" style={{position:"absolute",width:"100%",height:"100%",inset:0}}>
        <path d="M160 180 L220 115 300 130 350 80 420 120 490 95 560 145 650 120 720 190 810 210 770 290 820 350 740 390 700 480 620 455 560 520 490 470 430 520 360 455 300 470 250 390 180 360 210 280Z" fill="#b5a68a" opacity=".75" stroke="#e6d4ad" strokeWidth="3"/>
        <path d="M410 280 L480 230 550 245 600 300 570 370 500 390 430 350Z" fill="#9c302b" stroke="#edc98d" strokeWidth="5"/>
        <path d="M460 310 Q360 210 270 250 M490 300 Q610 210 690 240 M500 340 Q610 420 700 390" fill="none" stroke="#d6b477" strokeWidth="5" strokeDasharray="12 12" opacity=".9"/>
        <circle cx="500" cy="310" r="15" fill="#f4d69a"/><circle cx="500" cy="310" r="34" fill="none" stroke="#f4d69a" strokeWidth="2" opacity=".7"/>
        <text x="520" y="300" fill="#f4e9d4" fontSize="24" fontFamily="Arial">FRANCE</text>
      </svg>
      <div style={{position:"absolute",right:"8%",bottom:"12%",fontFamily:"Arial,sans-serif",fontSize:15,letterSpacing:4,color:"#e3d6c0"}}>AN EMPIRE IN MOTION</div>
    </AbsoluteFill>
    <AbsoluteFill style={{opacity:crack,background:"rgba(5,6,8,.36)"}}>
      <svg viewBox="0 0 1000 650" style={{width:"100%",height:"100%",position:"absolute"}}>
        <path d="M490 0 L465 110 520 175 450 260 535 330 470 410 520 500 490 650 M465 110 L360 160 320 250 M535 330 L660 300 720 220 M470 410 L350 480" fill="none" stroke="#f0d9ae" strokeWidth="5" opacity={crack}/>
      </svg>
      <div style={{position:"absolute",left:"8%",bottom:"12%",fontSize:34,fontStyle:"italic",color:"#f1dfc1",opacity:crack}}>And then… it all began to fall.</div>
    </AbsoluteFill>
    {dust.map((d,i)=><div key={i} style={{position:"absolute",left:d.left+"%",top:d.top+"%",width:d.size,height:d.size,borderRadius:"50%",background:"#e7d3ac",opacity:.12+((f+i*7)%30)/120,transform:`translateY(${Math.sin((f+i)*.07)*10}px)`}}/>)}
    <AbsoluteFill style={{background:"linear-gradient(0deg,rgba(0,0,0,.55),transparent 30%,transparent 75%,rgba(0,0,0,.2))"}}/>
  </AbsoluteFill>;
};
