// Vídeos prontos: os vídeos finais (pasta output/) do repositório público, em todos os ramos.
const REPO = "adrianoamaaral-creator/Edi-o-de-v-deo-", API = "https://api.github.com/repos/" + REPO, WEB = "https://github.com/" + REPO + "/blob/";
const MAIN = "claude/editar-video-bb-estetica-qxhl0h";   // o ramo principal vem primeiro nos links
const DAY = 86400000, NEW_DAYS = 3;
const CLIENTS = {
  bb: { name: "BB Lips", short: "BB", color: "#C2255C" },
  flor: { name: "Flor de Lótus", short: "FL", color: "#7048E8" },
  outro: { name: "Outros", short: "•", color: "#5C5F66" },
};
const FULL = { maxWidth: "infinity", maxHeight: "infinity" };
const system = ({ ground = { light: "#FFFFFF", dark: "#1F1F1F" }, well = { light: "#F4F4F4", dark: "#2C2C2C" }, ink = { light: "#1A1A1A", dark: "#EFEFEF" }, gray = { light: "#1A1A1AB3", dark: "#EFEFEFB3" }, accent = ink, muted = { light: "#1A1A1A9E", dark: "#EFEFEF8C" } } = {}) => {
  const t = (s, font, weight, o = {}) => Text(String(s), { font, weight, color: ink, lineLimit: 1, ...o });
  return { ground, well, ink, gray, accent, muted, t, second: (s, font = 15, o = {}) => t(s, font, "regular", { color: gray, ...o }),
    round: (icon, label, action, args, o = {}) => Button({ action, args }, Icon(icon, { label, font: 17, color: gray, width: 32, height: 32, ...o })),
    root: { containerBackground: { linear: [ground, ground] }, tint: accent, color: ink, lineGap: 3, padding: 4, ...FULL } }; };
const { ground, well, ink, gray, accent, t, second, round, root } = system({ ground: "#16161A", well: "#2A2A31", ink: "#F4F4F6", gray: "#F4F4F6B3", muted: "#F4F4F68C", accent: "#FF7A7D" });
const LEFT = { textAlign: "leading", maxWidth: "infinity", frameAlign: "leading" };
const need = (n, w, s) => Math.ceil(n * s * 0.52 / (w * 0.88)), room = (h, s) => Math.floor((h + 3) / (s * 1.2 + 3));
const fit = (n, w, h, sizes, strict) => sizes.find(s => need(n, w, s) <= room(h, s)) || (strict ? 0 : sizes[sizes.length - 1]);
const count = (n, one, many = one + "s") => n + " " + (+n === 1 ? one : many);

const nice = path => {
  const base = path.split("/").pop().replace(/\.mp4$/i, "");
  const client = /^BB_/i.test(base) ? "bb" : /flor_lotus\//i.test(path) || /^Flor_de_Lotus/i.test(base) ? "flor" : "outro";
  const title = base.replace(/^BB_/i, "").replace(/^Flor_de_Lotus_/i, "").replace(/_HQ$/i, "").replace(/_/g, " ").trim();
  return { client, title: title || base.replace(/_/g, " ") };
};
const get = async (url, what) => {
  const r = await fetch(url, { headers: { Accept: "application/vnd.github+json" } });
  if (!r.ok) throw new Error("HTTP " + r.status + " for " + what + ": " + (await r.text()).slice(0, 200));
  return r.json();
};
const isNew = (v, now) => v.since > 0 && now - v.since < NEW_DAYS * DAY;

// The motif: a clapper slate. Black and white stripes on top, the client's color under them.
const stripes = (w, h) => { const n = 4, k = 1 / n, s = 0.22, c = x => Math.min(1, Math.max(0, x)), d = [];
  for (let i = -1; i < n; i++) { const a = i * k; d.push(["M", c(a), 1], ["L", c(a + k / 2), 1], ["L", c(a + k / 2 + s), 0], ["L", c(a + s), 0], ["Z"]); }
  return ZStack({ width: w, height: h }, Rectangle({ fill: "#0E0E10" }), Path({ d, fill: "#F4F4F6", width: w, height: h })); };
const slate = (c, size = 32) => { const C = CLIENTS[c] || CLIENTS.outro, band = Math.round(size * 0.3);
  return VStack({ spacing: 0, width: size, height: size, cornerRadius: size * 0.25, background: C.color, label: C.name },
    stripes(size, band), Text(C.short, { font: 15, weight: "bold", color: "#FFFFFF", height: size - band, maxWidth: "infinity" })); };

widget = {
  layout: 2,
  initialState: { videos: [], first: {}, seenAll: false },
  refreshMinutes: 60,
  async load(ctx) {
    const branches = (await get(API + "/branches?per_page=100", "branches")).map(b => b.name).filter(Boolean);
    branches.sort((a, b) => (b === MAIN) - (a === MAIN));
    const trees = await Promise.all(branches.slice(0, 60).map(async n => ({ n, tree: (await get(API + "/git/trees/" + n + "?recursive=1", "tree")).tree || [] })));
    const found = new Map();
    for (const { n, tree } of trees) for (const e of tree)
      if (e && e.type === "blob" && /^output\/.+\.mp4$/i.test(e.path || "") && !found.has(e.path)) found.set(e.path, n);
    const first = {}, old = ctx.state.first || {}, had = ctx.state.seenAll;
    for (const p of found.keys()) first[p] = p in old ? old[p] : had ? ctx.now : 0;
    ctx.state.first = first;
    ctx.state.seenAll = true;
    ctx.state.videos = [...found].map(([path, n]) => ({ path, since: first[path], ...nice(path),
      url: WEB + n + "/" + path.split("/").map(encodeURIComponent).join("/") }))
      .sort((a, b) => b.since - a.since || a.client.localeCompare(b.client) || a.title.localeCompare(b.title));
  },
  leftOut: { small: ["refresh"] },
  actions: { async refresh(ctx) { await widget.load(ctx); } },
  render(ctx) {
    const W = ctx.width, H = ctx.height, f = ctx.family, w = W - 40, list = ctx.state.videos || [], now = ctx.now;
    const base = { ...root, spacing: 0, align: "leading" }, headed = { ...base, padding: { horizontal: 4, bottom: 4 } };
    const fresh = list.filter(v => isNew(v, now)).length, total = count(list.length, "vídeo");
    const by = Object.keys(CLIENTS).map(k => ({ k, n: list.filter(v => v.client === k).length })).filter(c => c.n > 0);
    const again = round("arrow-clockwise", "Atualizar", "refresh", {}, { frameAlign: "trailing" });
    if (!list.length) return VStack({ ...base, spacing: 4 }, slate("outro", f === "small" ? 32 : 44), Spacer(),
      t(ctx.loadError ? "Sem dados" : "Buscando", f === "small" ? 17 : 20, "semibold", LEFT),
      second("Vídeos prontos", f === "small" ? 13 : 15, LEFT));
    const badge = (v, size = 15) => t("Novo", size, "semibold", { color: accent, fixedSize: true, hidden: !isNew(v, now) });
    const name = (v, size, lines, o = {}) => t(v.title, size, "semibold", { lineLimit: lines, ...LEFT, ...o });
    const row = (v, h, size, lines, slateSize = 32) => Link(v.url, HStack({ spacing: 12, height: h, maxWidth: "infinity" }, slate(v.client, slateSize), name(v, size, lines), badge(v, size)));

    if (f === "small") { const h = H - 68, size = fit(Math.max(...list.map(v => v.title.length)), w, h - 40, [15, 13]);
      return VStack(headed, List({ id: "videos", spacing: 0 }, Header({ height: 32 }, t(total, 15, "semibold", { minScale: 0.8, ...LEFT })),
        list.map(v => ZStack({ align: "topLeading", height: h, maxWidth: "infinity" },
          name(v, size, room(h - 40, size), { height: h, frameAlign: "bottomLeading", minScale: 0.8 }),
          Link(v.url, HStack({ spacing: 8, height: 32 }, slate(v.client, 32), badge(v, size))))))); }

    if (f === "medium") return ZStack({ ...headed, align: "topTrailing" }, List({ id: "videos", spacing: 0 },
      Header({ height: 32, padding: { trailing: 32 } }, t(total + " prontos", 17, "semibold", { minScale: 0.8, ...LEFT })),
      list.map(v => row(v, (H - 68) / 2, 15, 2))), again);

    // Large, extraLarge, extraWide: the count inside a large slate, the split by client beside it, then all the videos.
    const big = 96, hero = HStack({ spacing: 16, height: big },
      VStack({ spacing: 0, width: big, height: big, cornerRadius: "concentric", background: well },
        stripes(big, 26), t(String(list.length), 34, "bold", { contentTransition: "numericText", accentable: true, height: big - 26, maxWidth: "infinity" })),
      VStack({ align: "leading", spacing: 8, maxWidth: "infinity" }, second("Vídeos prontos", 15),
        by.map(c => t(CLIENTS[c.k].name + " · " + c.n, 15, "semibold")),
        t(fresh ? count(fresh, "novo") : "Nada novo", 15, "semibold", { color: fresh ? accent : gray })));
    const split = cw => VStack({ align: "leading", spacing: 8, height: 64, width: cw }, second("Por cliente", 15),
      HStack({ spacing: 4, height: 12, label: by.map(c => CLIENTS[c.k].name + " " + c.n).join(", ") },
        by.map(c => Capsule({ fill: CLIENTS[c.k].color, width: Math.max(12, (cw - 4 * (by.length - 1)) * c.n / list.length) }))),
      HStack({ spacing: 16 }, by.map(c => t(CLIENTS[c.k].name + " " + Math.round(c.n / list.length * 100) + "%", 13, "regular", { color: gray }))));
    const listOf = (h, pitch = 42) => { const n = Math.max(1, Math.floor((h - 32) / pitch)), rh = (h - 32) / n;
      return ZStack({ align: "topTrailing" }, List({ id: "videos", spacing: 0 },
        Header({ height: 32, padding: { trailing: 32 } }, t("Todos os vídeos", 17, "semibold", { minScale: 0.8, ...LEFT })),
        list.map(v => row(v, rh, 15, 2))), again); };
    if (f === "extraWide") { const cw = (W - 72) / 2;
      return HStack({ ...base, align: "top", spacing: 32, padding: { horizontal: 4, top: 4 } },
        VStack({ align: "leading", spacing: 24, width: cw }, hero, split(cw), Spacer({ minLength: 0 })),
        VStack({ width: cw }, listOf(H - 36))); }
    const xl = f === "extraLarge", top = big + 16 + (xl ? 64 + 16 : 0);
    return VStack({ ...base, spacing: 16, padding: { horizontal: 4, top: 4 } }, hero, xl ? split(w) : null, listOf(H - 36 - top, xl ? 56 : 42));
  },
  extraWide: ctx => widget.render(ctx),
  lockScreen: {
    circular: ctx => VStack({ spacing: 0 }, Icon("film-slate", { font: 17, label: "Vídeos prontos" }), Text(String((ctx.state.videos || []).length), { font: 20, weight: "bold", lineLimit: 1, minScale: 0.6 })),
    rectangular: ctx => { const l = ctx.state.videos || [], n = l.filter(v => isNew(v, ctx.now)).length;
      return VStack({ align: "leading", spacing: 0, maxWidth: "infinity", frameAlign: "leading" },
        Text("Vídeos prontos", { font: 15, weight: "semibold", lineLimit: 1 }),
        Text(l.length ? count(l.length, "vídeo") + " no total" : "Buscando", { font: 15, lineLimit: 1, minScale: 0.6 }),
        Text(n ? count(n, "novo") : "Nada novo", { font: 15, lineLimit: 1, color: "secondary" })); },
    inline: ctx => Text(count((ctx.state.videos || []).length, "vídeo") + " prontos"),
  },
};
