// Renderiza o reel vertical (story.html) quadro a quadro em PNG 1080x1920.
// Uso: node render.js PASTA_SAIDA [t_inicial t_final passo]
const { chromium } = require("playwright");
const path = require("path"), fs = require("fs");
const TL = JSON.parse(fs.readFileSync(path.join(__dirname, "timeline.json")));
const OUT = process.argv[2]; fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const b = await chromium.launch({ args: ["--allow-file-access-from-files"] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto("file://" + path.join(__dirname, "story.html"));
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(500);
  const t0 = +(process.argv[3] ?? 0), t1 = +(process.argv[4] ?? TL.duration), step = +(process.argv[5] ?? 1 / TL.fps);
  for (let f = Math.round(t0 * TL.fps); f / TL.fps < t1 - 1e-6; f += Math.max(1, Math.round(step * TL.fps))) {
    await p.evaluate(([t, TL]) => window.render(t, TL), [f / TL.fps, TL]);
    await p.screenshot({ path: path.join(OUT, `f_${String(f).padStart(4, "0")}.png`) });
  }
  await b.close();
})();
