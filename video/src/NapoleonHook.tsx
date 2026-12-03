import React from 'react';
import {AbsoluteFill, Img, interpolate, Sequence, useCurrentFrame, useVideoConfig} from 'remotion';

const shots = [
  {src:'https://d2ol7oe51mr4n9.cloudfront.net/user_3LEerOWQ7nPRW7kWuFqVIjM5sD0/d3e09ad3-02af-47ae-80e0-0c7b11dfd0cb.png', kicker:'THE NAPOLEON STORY', title:'ONE MAN.', sub:'A continent would remember his name.', start:0, duration:126, zoom:[1.03,1.15], x:[0,-2], y:[0,-1]},
  {src:'https://d2ol7oe51mr4n9.cloudfront.net/user_3LEerOWQ7nPRW7kWuFqVIjM5sD0/5e22405b-3484-4b2f-9357-c5c6226f42d7.png', kicker:'THE EMPIRE EXPANDS', title:'ALL OF EUROPE.', sub:'His ambition redrew the map.', start:108, duration:126, zoom:[1.12,1.02], x:[-3,2], y:[0,1]},
  {src:'https://d2ol7oe51mr4n9.cloudfront.net/user_3LEerOWQ7nPRW7kWuFqVIjM5sD0/ed2ce010-6c45-479a-829f-bf6a160c17e8.png', kicker:'THE MAN BEHIND THE CROWN', title:'A LEGEND. A MAN.', sub:'Brilliant. Relentless. Unstoppable.', start:216, duration:108, zoom:[1.08,1.2], x:[2,-1], y:[0,-2]},
  {src:'https://d2ol7oe51mr4n9.cloudfront.net/user_3LEerOWQ7nPRW7kWuFqVIjM5sD0/f22325ff-986c-48b5-9105-6a148325b641.png', kicker:'THE PRICE OF CONQUEST', title:'UNTIL THE WORLD FOUGHT BACK.', sub:'The rise. The fall. The man who changed Europe.', start:306, duration:144, zoom:[1.02,1.16], x:[0,3], y:[1,-1]},
];

const gold = '#d7b77b';
const Shot: React.FC<{shot: typeof shots[number]}> = ({shot}) => {
  const frame = useCurrentFrame();
  const local = frame;
  const progress = interpolate(local,[0,shot.duration],[0,1],{extrapolateLeft:'clamp',extrapolateRight:'clamp'});
  const fadeIn = interpolate(local,[0,18],[0,1],{extrapolateLeft:'clamp',extrapolateRight:'clamp'});
  const fadeOut = interpolate(local,[shot.duration-18,shot.duration],[1,0],{extrapolateLeft:'clamp',extrapolateRight:'clamp'});
  const opacity = Math.min(fadeIn,fadeOut);
  const titleOpacity = interpolate(local,[12,30],[0,1],{extrapolateLeft:'clamp',extrapolateRight:'clamp'});
  const titleY = interpolate(local,[12,30],[28,0],{extrapolateLeft:'clamp',extrapolateRight:'clamp'});
  const scale = interpolate(progress,[0,1],shot.zoom);
  const x = interpolate(progress,[0,1],shot.x);
  const y = interpolate(progress,[0,1],shot.y);
  return <AbsoluteFill style={{opacity,overflow:'hidden',background:'#08090b'}}>
    <Img src={shot.src} style={{width:'100%',height:'100%',objectFit:'cover',transform:`scale(${scale}) translate(${x}%,${y}%)`,filter:'saturate(.86) contrast(1.08)'}} />
    <AbsoluteFill style={{background:'linear-gradient(90deg,rgba(4,5,7,.82) 0%,rgba(4,5,7,.34) 48%,rgba(4,5,7,.04) 100%),linear-gradient(0deg,rgba(0,0,0,.64),transparent 45%,rgba(0,0,0,.16))'}} />
    <div style={{position:'absolute',left:120,top:130,color:gold,fontFamily:'Arial,sans-serif',fontSize:19,letterSpacing:7,fontWeight:600,opacity:titleOpacity}}>{shot.kicker}</div>
    <div style={{position:'absolute',left:112,top:'39%',width:1120,color:'#f5efe4',fontFamily:'Georgia,serif',fontSize:76,lineHeight:1.02,fontWeight:700,letterSpacing:-2,opacity:titleOpacity,transform:`translateY(${titleY}px)`,textShadow:'0 5px 35px rgba(0,0,0,.5)'}}>{shot.title}</div>
    <div style={{position:'absolute',left:120,bottom:142,color:'#e4d9c7',fontFamily:'Arial,sans-serif',fontSize:22,letterSpacing:1.2,opacity:titleOpacity}}>{shot.sub}</div>
    <div style={{position:'absolute',left:120,bottom:110,width:100,height:2,background:gold,transformOrigin:'left',transform:`scaleX(${interpolate(local,[25,48],[0,1],{extrapolateLeft:'clamp',extrapolateRight:'clamp'})})`}} />
    <div style={{position:'absolute',inset:0,border:'1px solid rgba(215,183,123,.13)',boxShadow:'inset 0 0 160px rgba(0,0,0,.35)'}} />
  </AbsoluteFill>;
};

export const NapoleonHook: React.FC = () => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const grainDots = Array.from({length:42},(_,i)=>({x:(i*47)%100,y:(i*29)%100,r:1+(i%2)}));
  return <AbsoluteFill style={{background:'#08090b',overflow:'hidden'}}>
    {shots.map((shot,i)=><Sequence key={i} from={shot.start} durationInFrames={shot.duration}><Shot shot={shot}/></Sequence>)}
    <AbsoluteFill style={{pointerEvents:'none',opacity:.14}}>{grainDots.map((p,i)=><div key={i} style={{position:'absolute',left:`${p.x}%`,top:`${p.y}%`,width:p.r,height:p.r,background:'#f5e7ce',borderRadius:'50%'}} />)}</AbsoluteFill>
    <div style={{position:'absolute',right:76,bottom:52,color:'rgba(245,239,228,.48)',fontFamily:'Arial,sans-serif',fontSize:12,letterSpacing:4}}>A HISTORICAL DOCUMENTARY</div>
    <AbsoluteFill style={{background:'linear-gradient(90deg,rgba(0,0,0,.1),transparent 30%,transparent 70%,rgba(0,0,0,.1))',pointerEvents:'none'}} />
  </AbsoluteFill>;
};
