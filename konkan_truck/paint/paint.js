// Hand-painted truck art, drawn from scratch as SVG and rasterised with Chromium. usage: node paint.js OUTDIR
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const out=process.argv[2];fs.mkdirSync(out,{recursive:true});
const font=fs.readFileSync(path.join(__dirname,'../assets/fonts/mukta-dev-800.ttf')).toString('base64');
const OR='#c8500f',TE='#0f6a66',CR='#f1e2bd',PK='#d9487a',YE='#f0b323',BL='#143f8c',GR='#2f7a3a',RD='#a51d1d';
const petal=(a,l,w,f)=>`<path transform="rotate(${a})" d="M0 0C${-w} ${-l*.35} ${-w*.7} ${-l*.8} 0 ${-l}C${w*.7} ${-l*.8} ${w} ${-l*.35} 0 0Z" fill="${f}" stroke="${CR}" stroke-width="2.5"/>`;
const lotus=(x,y,s=1)=>`<g transform="translate(${x} ${y}) scale(${s})">
<path d="M-95 14Q-50 44 0 22Q50 44 95 14Q50 62 0 46Q-50 62 -95 14Z" fill="${GR}"/>
${[-78,78,-56,56].map(a=>petal(a,82,24,'#b52f62')).join('')}${[-34,34].map(a=>petal(a,92,25,PK)).join('')}${petal(0,98,27,'#f08aa8')}
${[-16,16].map(a=>petal(a,60,14,'#f7c3cf')).join('')}<circle cy="-8" r="12" fill="${YE}"/></g>`;
const feather=(a,l)=>`<g transform="rotate(${a})"><path d="M0 0Q8 ${-l/2} 0 ${-l}" stroke="${GR}" stroke-width="5" fill="none"/><ellipse cy="${-l}" rx="17" ry="25" fill="${GR}" stroke="${CR}" stroke-width="2"/><ellipse cy="${-l+3}" rx="11" ry="16" fill="${YE}"/><ellipse cy="${-l+5}" rx="7" ry="10" fill="${BL}"/></g>`;
const peacock=(x,y,s,f=1)=>`<g transform="translate(${x} ${y}) scale(${s*f} ${s})">
${[-128,-116,-104,-92,-80].map((a,i)=>feather(a,170+(i%2)*32)).join('')}${[-122,-110,-98,-86].map(a=>feather(a,115)).join('')}
<path d="M-40 -4C-20 -46 26 -40 34 -78C38 -104 30 -122 44 -134C58 -144 74 -132 70 -114C66 -88 78 -46 52 -12C34 14 -14 18 -40 -4Z" fill="${BL}" stroke="${CR}" stroke-width="3"/>
<path d="M-22 -8C0 -30 28 -24 40 -46C44 -20 20 4 -22 -8Z" fill="${TE}"/><path d="M69 -128L92 -119L69 -115Z" fill="${YE}"/><circle cx="58" cy="-125" r="4.5" fill="#fff"/><circle cx="59" cy="-125" r="2.2"/>
${[-12,0,12].map(a=>`<g transform="translate(54 -139) rotate(${a})"><path d="M0 0V-22" stroke="${BL}" stroke-width="3"/><circle cy="-25" r="5" fill="${YE}"/></g>`).join('')}
<path d="M6 8V40M24 6V40" stroke="${YE}" stroke-width="5"/></g>`;
const border=(w,h,m,c1=TE,c2=YE)=>{let s=`<rect x="${m}" y="${m}" width="${w-2*m}" height="${h-2*m}" fill="none" stroke="${c1}" stroke-width="${m*.9}"/><rect x="${m*1.75}" y="${m*1.75}" width="${w-3.5*m}" height="${h-3.5*m}" fill="none" stroke="${c2}" stroke-width="${m*.16}"/>`;
 const n=Math.round((w-2*m)/(m*1.6)),k=Math.round((h-2*m)/(m*1.6)),d=(x,y)=>`<circle cx="${x}" cy="${y}" r="${m*.27}" fill="${CR}"/><circle cx="${x}" cy="${y}" r="${m*.12}" fill="${RD}"/>`;
 for(let i=0;i<=n;i++){const x=m+(w-2*m)*i/n;s+=d(x,m)+d(x,h-m)}for(let i=1;i<k;i++){const y=m+(h-2*m)*i/k;s+=d(m,y)+d(w-m,y)}return s};
const T=(x,y,z,t,f,st=RD)=>`<text x="${x}" y="${y}" font-size="${z}" text-anchor="middle" fill="${f}" stroke="${st}" stroke-width="${z*.09}" paint-order="stroke" stroke-linejoin="round">${t}</text>`;
const vine=(x0,x1,y,n)=>{let s='',p=`M${x0} ${y}`;const d=(x1-x0)/n;for(let i=0;i<n;i++){const x=x0+d*i,u=i%2?1:-1;p+=`q${d/2} ${u*26} ${d} 0`;s+=`<ellipse transform="translate(${x+d/2} ${y+u*24}) rotate(${u*30})" rx="17" ry="8" fill="${GR}"/><circle cx="${x+d}" cy="${y}" r="9" fill="${PK}" stroke="${CR}" stroke-width="2"/>`}return `<path d="${p}" fill="none" stroke="${GR}" stroke-width="5"/>`+s};
const P={
 crown:[2048,420,TE,border(2048,420,26,RD)+peacock(420,285,1.05,-1)+peacock(1628,285,1.05,1)+T(1024,262,190,'कोकणची राणी',YE)+vine(620,1430,338,9)],
 door:[900,1024,OR,border(900,1024,30)+lotus(450,560,2.5)+vine(150,750,800,7)+vine(150,750,240,7)],
 cowl:[1400,700,OR,border(1400,700,24)+peacock(760,470,1.75,1)+vine(140,1260,600,11)],
 tail:[2048,1240,'#8f3413',border(2048,1240,34)+T(1024,330,215,'HORN OK PLEASE',YE)+lotus(1024,690,2.7)+peacock(400,760,1.45,-1)+peacock(1648,760,1.45,1)+T(1024,1060,185,'चला कोकणात',CR)],
 plank:[2048,170,'#8f3413',vine(40,2008,85,18)+`<path d="M0 10H2048M0 160H2048" stroke="${TE}" stroke-width="16"/><path d="M0 24H2048M0 146H2048" stroke="${YE}" stroke-width="4"/>`],
 bumper:[2048,240,'#e9e1cf',Array.from({length:17},(_,i)=>`<path d="M${i*128} 0h64l-64 240h-64z" fill="${i%2?RD:TE}"/>`).join('')+lotus(420,140,1)+lotus(1628,140,1)],

 mile:[512,768,'#e8e2d2',`<path d="M0 0H512V250H0Z" fill="${YE}"/><g style="font-size:0"></g>`+`<text x="256" y="430" font-size="150" text-anchor="middle" fill="#191512">कोकण</text><text x="256" y="640" font-size="190" text-anchor="middle" fill="#191512">१२</text>`],
};
(async()=>{const b=await chromium.launch();const p=await b.newPage();for(const[k,[w,h,bg,s]]of Object.entries(P)){await p.setViewportSize({width:w,height:h});
await p.setContent(`<style>@font-face{font-family:M;src:url(data:font/ttf;base64,${font})}*{margin:0}text{font-family:M;font-weight:800}</style><svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}"><rect width="100%" height="100%" fill="${bg}"/>${s}</svg>`);
await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(150);await p.screenshot({path:`${out}/${k}.png`})}await b.close()})();
