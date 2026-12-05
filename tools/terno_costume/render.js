// Renderiza scene.html quadro a quadro.
// Uso: node render.js frames  > video.rgb   (PNG concatenados em stdout, 30 fps)
//      node render.js preview DIR t1 t2 ...  (PNGs de pré-visualização)
//      node render.js sfx  > sfx.json         (eventos de som)
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [mode, ...rest] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.join(__dirname, 'scene.html'));
  await p.evaluate(() => document.fonts.ready);
  const el = await p.$('#stage');
  if (mode === 'sfx') { process.stdout.write(JSON.stringify(await p.evaluate(() => window.SFX))); }
  else if (mode === 'preview') {
    const [dir, ...ts] = rest;
    for (const t of ts) { await p.evaluate(t => setT(t), +t); await el.screenshot({ path: `${dir}/f_${t}.png` }); }
  } else {
    const dur = await p.evaluate(() => window.DUR); const n = Math.round(dur * 30);
    for (let i = 0; i < n; i++) {
      await p.evaluate(t => setT(t), i / 30);
      const buf = await el.screenshot({ type: 'png' });
      if (!process.stdout.write(buf)) await new Promise(r => process.stdout.once('drain', r));
      if (i % 60 === 0) process.stderr.write(`frame ${i}/${n}\n`);
    }
  }
  await b.close();
})();
