// Draws every caption (and the closing true-story line) as a transparent 1080x1920 picture and writes the ffmpeg concat list.
// usage: node captions.js <captions.json> <out_dir>
const fs = require('fs'), {chromium} = require('playwright'); const [,, J, D] = process.argv; const DUR = 50, NOTE = [45.4, 50];
(async () => {
  const C = JSON.parse(fs.readFileSync(J)), cut = [...new Set([0, DUR, ...NOTE, ...C.flatMap(c => [c.from, c.to])])].filter(t => t <= DUR).sort((a, b) => a - b);
  const b = await chromium.launch(), p = await b.newPage({viewport: {width: 1080, height: 1920}}); fs.mkdirSync(D, {recursive: true}); let L = 'ffconcat version 1.0\n', last;
  for (let i = 0; i + 1 < cut.length; i++) {
    const t = (cut[i] + cut[i + 1]) / 2, c = C.find(x => t >= x.from && t < x.to), n = t >= NOTE[0] && t < NOTE[1], f = `${D}/${String(i).padStart(3, '0')}.png`;
    await p.setContent(`<body style="margin:0;font-family:Arial,'Liberation Sans',sans-serif;color:#fff;text-align:center;white-space:pre-line;-webkit-text-stroke:7px rgba(12,16,22,.88);paint-order:stroke fill;text-shadow:0 3px 14px rgba(0,0,0,.35)">`
      + (c ? `<div style="position:absolute;left:60px;right:60px;bottom:485px;font-size:${c.text === 'JUMP!' ? 150 : 82}px;line-height:${c.text === 'JUMP!' ? 160 : 96}px;font-weight:${c.text === 'JUMP!' ? 700 : 400}">${c.text}</div>` : '')
      + (n ? `<div style="position:absolute;left:60px;right:60px;top:300px;font-size:46px;line-height:64px;-webkit-text-stroke-width:5px">Sachchi ghatna se prerit\n2 February 1970, Montana, USA</div>` : '') + '</body>');
    await p.screenshot({path: f, omitBackground: true}); L += `file '${f}'\nduration ${(cut[i + 1] - cut[i]).toFixed(3)}\n`; last = f;
  }
  fs.writeFileSync(`${D}/list.txt`, L + `file '${last}'\n`); await b.close(); console.log(cut.length - 1, 'pictures');
})();
