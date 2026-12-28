// lays the words over the rendered plate.  usage: node make.js PLATE.png FONT.ttf OUT.jpg "LINE 1" "LINE 2"
const { chromium } = require('playwright'), fs = require('fs'); const [plate, font, out, a, b] = process.argv.slice(2); const u = f => fs.readFileSync(f).toString('base64');
const html = `<style>@font-face{font-family:P;src:url(data:font/ttf;base64,${u(font)})}*{margin:0}body{width:1920px;height:1080px;overflow:hidden;position:relative;font-family:P}
img{position:absolute;width:1920px;height:1080px;filter:contrast(1.07) saturate(1.32) brightness(1.02)}
.v{position:absolute;inset:0;background:linear-gradient(100deg,rgba(4,18,40,.30),rgba(4,18,40,.08) 42%,transparent 56%)}
.t{position:absolute;left:64px;white-space:nowrap;line-height:1;letter-spacing:-1px;word-spacing:18px;paint-order:stroke;-webkit-text-stroke:22px #0b1420;filter:drop-shadow(0 8px 10px rgba(0,0,0,.45))}
.a{top:62px;color:#fff}.b{top:274px;color:#ffd21e}svg{position:absolute;inset:0;filter:drop-shadow(0 5px 6px rgba(0,0,0,.4))}</style>
<img src="data:image/png;base64,${u(plate)}"><div class=v></div>
<svg width=1920 height=1080 fill=none stroke-linecap=round><ellipse cx=470 cy=838 rx=372 ry=128 fill="rgba(255,214,40,.16)" stroke="#0b1420" stroke-width=22 stroke-dasharray="58 42"/><ellipse cx=470 cy=838 rx=372 ry=128 stroke="#ffd21e" stroke-width=13 stroke-dasharray="58 42"/></svg>
<div class=t style="left:auto;width:940px;text-align:center;left:0;top:712px;font-size:250px;color:#fff">?</div>
<div class="t a">${a}</div><div class="t b">${b}</div>
`;
(async () => { const br = await chromium.launch(), p = await br.newPage({ viewport: { width: 1920, height: 1080 } }); await p.setContent(html); await p.evaluate(() => document.fonts.ready); await p.evaluate(() => { for (const [q, w] of [['.a', 900], ['.b', 860]]) { const e = document.querySelector(q); let s = 230; do { e.style.fontSize = s-- + 'px' } while (e.offsetWidth > w) } }); await p.screenshot({ path: out, type: 'jpeg', quality: 90 }); await br.close() })();
