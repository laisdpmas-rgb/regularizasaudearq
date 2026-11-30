// node exportar.js  -> planta_humanizada.png (3x) e planta_humanizada.pdf (vetorial)
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const svg = fs.readFileSync(__dirname + '/planta_humanizada.svg', 'utf8');
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1330, height: 640 }, deviceScaleFactor: 3 });
  await p.setContent(`<style>@page{size:1330px 640px;margin:0}html,body{margin:0}svg{display:block}</style>${svg}`);
  await p.waitForTimeout(300);
  await p.screenshot({ path: __dirname + '/planta_humanizada.png' });
  await p.pdf({ path: __dirname + '/planta_humanizada.pdf', width: '1330px', height: '640px', printBackground: true });
  await b.close();
})();
