// Renders Indian NH-style green direction boards to PNG (Devanagari needs a browser's text shaping).
// usage: node make_signs.js   (from this folder)
const { chromium } = require("playwright");
const fs = require("fs"), path = require("path");
const font = fs.readFileSync(path.join(__dirname, "Mukta-ExtraBold.ttf")).toString("base64");
const BOARDS = {
  sign_pune: { nh: "48", rows: [["↑", "पुणे", "PUNE", "64"], ["←", "दिल्ली", "DELHI", "1406"], ["→", "लोणावळा", "LONAVALA", "12"]] },
  sign_mumbai: { nh: "48", rows: [["↑", "मुंबई", "MUMBAI", "92"], ["→", "दिल्ली", "DELHI", "1412"]] },
  sign_mumbai2: { nh: "48", rows: [["↑", "मुंबई", "MUMBAI", "88"], ["↑", "नवी मुंबई", "NAVI MUMBAI", "71"]] },
};
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1600, height: 1000 } });
  for (const [name, d] of Object.entries(BOARDS)) {
    const rows = d.rows.map(([a, hi, en, km]) => `<div class=r><div class=ar>${a}</div><div class=nm><div class=hi>${hi}</div><div class=en>${en}</div></div><div class=km>${km}</div></div>`).join("");
    const H = 260 + d.rows.length * 230;
    await p.setViewportSize({ width: 1600, height: H });
    await p.setContent(`<style>@font-face{font-family:M;src:url(data:font/ttf;base64,${font})}
      html,body{margin:0;background:#0b6b33}
      .b{box-sizing:border-box;width:1600px;height:${H}px;border:26px solid #fff;border-radius:40px;background:#0b6b33;color:#fff;font-family:M;padding:30px 70px}
      .top{display:flex;align-items:center;gap:30px;margin-bottom:10px}
      .nh{background:#f4c400;color:#111;border:8px solid #111;border-radius:18px;padding:0 34px;font-size:96px;line-height:130px}
      .r{display:flex;align-items:center;height:230px;border-top:6px solid rgba(255,255,255,.5)}
      .ar{width:200px;font-size:190px;line-height:1;-webkit-text-stroke:12px #fff}
      .nm{flex:1}.hi{font-size:120px;line-height:1.05}.en{font-size:88px;line-height:1;letter-spacing:4px}
      .km{font-size:150px}</style>
      <div class=b><div class=top><div class=nh>NH ${d.nh}</div></div>${rows}</div>`);
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(__dirname, name + ".png") });
    console.log(name, 1600, H);
  }
  await b.close();
})();
