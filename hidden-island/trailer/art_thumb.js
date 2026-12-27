// art_thumb.js <picture.png> <out.jpg>: two Hindi lines on the thumbnail
const {chromium}=require('playwright'),fs=require('fs');const [,,p,o]=process.argv;const b=(f,m)=>`data:${m};base64,`+fs.readFileSync(f).toString('base64');
(async()=>{const br=await chromium.launch(),g=await br.newPage({viewport:{width:1280,height:720},deviceScaleFactor:1.5});
await g.setContent(`<style>@font-face{font-family:B;src:url(${b(__dirname+'/Baloo2-dev-800.woff2','font/woff2')})}*{margin:0}body{width:1280px;height:720px;overflow:hidden;background:url(${b(p,'image/png')}) center/cover;font-family:B;position:relative}
.t{position:absolute;left:34px;line-height:1;white-space:nowrap;transform:rotate(-3deg);transform-origin:left bottom;paint-order:stroke fill;-webkit-text-stroke:22px #000;filter:drop-shadow(0 8px 0 rgba(0,0,0,.65)) drop-shadow(0 0 26px rgba(0,0,0,.8))}
.a{bottom:182px;font-size:142px;color:#fff}.b{bottom:10px;font-size:176px;color:#ffe100}</style><div class="t a">पीछे मत</div><div class="t b">देखना!</div>`);
await g.evaluate(()=>document.fonts.ready);await g.waitForTimeout(300);await g.screenshot({path:o,type:'jpeg',quality:93});await br.close()})()
