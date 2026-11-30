// Renderiza a "tela" (site.html, 1600x1000) quadro a quadro, conforme timeline.json.
// Uso: node render_screen.js PASTA_SAIDA [t_inicial t_final passo]
const { chromium } = require("playwright");
const path = require("path"), fs = require("fs");
const TL = JSON.parse(fs.readFileSync(path.join(__dirname, "timeline.json")));
const OUT = process.argv[2]; fs.mkdirSync(OUT, { recursive: true });
const END = TL.shots.find(s => s.id === "end").t0;
const cl = x => Math.min(Math.max(x, 0), 1);
const sm = x => { x = cl(x); return x * x * (3 - 2 * x); };
// trajetória do cursor (t, x, y) em pixels da tela
const K = [[0,1250,760],[2.2,1180,720],[4.6,1000,640],[5.2,235,330],[6.4,515,340],[7.3,805,330],[8.0,830,360],[9.2,1095,330],[10.2,1000,420],
           [11.05,232,330],[12.3,560,560],[13.0,500,540],[13.5,520,500]];
const SL = [[13.6,.5],[14.4,.08],[15.2,.92],[15.4,.6]]; // posição do comparador durante o arraste
function interp(keys, t) {
  if (t <= keys[0][0]) return keys[0].slice(1);
  for (let i = 1; i < keys.length; i++) if (t <= keys[i][0]) {
    const [a, b] = [keys[i - 1], keys[i]], u = sm((t - a[0]) / (b[0] - a[0]));
    return a.slice(1).map((v, j) => v + (b[j + 1] - v) * u);
  }
  return keys[keys.length - 1].slice(1);
}
function state(t) {
  const flip = [0, 0, 0, 0, 0];
  for (const [i, tf] of TL.flips) flip[i] = cl((t - tf) / 0.6);
  if (t < TL.shots[1].t0) flip[0] = cl((t - TL.hook_flip) / 0.6);
  const [d0, d1] = TL.drag;
  let slider = .5, [x, y] = interp(K, t);
  if (t >= d0) { slider = interp(SL, Math.min(t, d1))[0]; x = 190 + 660 * slider; y = 500; }
  let press = 0, ring = 0;
  for (const c of TL.clicks) { if (Math.abs(t - c) < .1) press = 1; if (t >= c && t < c + .4) ring = (t - c) / .4; }
  if (t >= d0 && t <= d1) press = 1;
  const lift = [0, 0, 0, 0, 0].map((_, i) => {
    const cx = 220 + 290 * i; const inside = Math.abs(x - cx) < 120 && y > 190 && y < 530;
    return inside && t < 11.3 ? 1 : 0;
  });
  return { t, flip, lift, cur: { x, y, press, show: t < 15.8 }, ring, modal: t >= 11.3 && t < 15.8 ? cl((t - 11.3) / 0.7) : 0, slider, page: t >= 15.8 ? "dos" : "home" };
}
(async () => {
  const b = await chromium.launch({ args: ["--allow-file-access-from-files"] });
  const p = await b.newPage({ viewport: { width: 1600, height: 1000 } });
  await p.goto("file://" + path.join(__dirname, "site.html"));
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(500);
  const t0 = +(process.argv[3] ?? 0), t1 = +(process.argv[4] ?? END), step = +(process.argv[5] ?? 1 / TL.fps);
  // suaviza o "lift" no tempo (hover com transição)
  let lift = [0, 0, 0, 0, 0];
  for (let f = Math.round(t0 * TL.fps), n = 0; f / TL.fps < t1 - 1e-6; f += Math.max(1, Math.round(step * TL.fps)), n++) {
    const s = state(f / TL.fps);
    lift = lift.map((v, i) => v + (s.lift[i] - v) * 0.25); s.lift = lift;
    await p.evaluate(s => window.setState(s), s);
    await p.screenshot({ path: path.join(OUT, `s_${String(f).padStart(4, "0")}.png`) });
  }
  await b.close();
})();
