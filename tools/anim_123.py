"""Flor de Lótus · Reel "Qual você escolheria? 1, 2 ou 3" — versão dinâmica, cortes na batida (120 BPM).

Gancho com as fotos piscando no ritmo → abertura de cada rodada → cada vestido entra deslizando,
com número gigante rosé e brilhos → os 3 juntos com destaque pulsando → chamada final.
Margens do Instagram: nada importante acima de y=250, abaixo de y=1520 nem à direita de x=930.
Fotos sem alteração de cor; textos só na faixa de baixo (nunca sobre rosto).

Uso: python3 tools/anim_123.py SAIDA.mp4 [DURACAO] [INICIO]
Música: tools/musica_animada.py (mesmo BPM).
"""
import math
import subprocess
import sys
from multiprocessing import Pool

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import anim_ajustes as A  # noqa: E402
import anim_ajustes_voz as V  # noqa: E402
from anim_ajustes import (BRANCO, FPS, H, ROSA, S, W, clamp, ease, fade, font, layer, line,  # noqa: E402
                          prog, spaced, text_parts)

DRIVE = "/home/user/Edi-o-de-v-deo-/assets/flor_lotus/drive/"
BEAT = 0.5

# rodadas: (etiqueta, título da abertura, [(foto, centro x, legenda em 2 linhas), ...])
RODADAS = [
    ("MADRINHA DE VERDE", [("Madrinha de ", False), ("verde", True)], [
        ("vestido_verde_brilho_fenda.jpg", 585, ("Brilho", "e fenda")),
        ("vestido_verde_esmeralda_bordado.jpg", 585, ("Bordado", "esmeralda")),
        ("vestido_verde_oliva_cetim.jpg", 560, ("Cetim", "drapeado")),
    ]),
    ("FESTA À NOITE", [("Festa à ", False), ("noite", True)], [
        ("vestido_azul_marinho_ombro_a_ombro.jpg", 585, ("Ombro", "a ombro")),
        ("vestido_preto_sereia.jpg", 585, ("Sereia", "clássico")),
        ("vestido_bronze_cetim.jpg", 360, ("Cetim", "bronze")),
    ]),
]
HOOK_FIM = 3.0          # 6 batidas
ABERT = 1.0             # abertura da rodada: 2 batidas
FOTO = 2.0              # cada vestido: 4 batidas
RECAP = 3.0             # os 3 juntos: 6 batidas
INI = []
_t = HOOK_FIM
for _ in RODADAS:
    INI.append(_t)
    _t += ABERT + 3 * FOTO + RECAP
FINAL = _t
DUR = FINAL + 3.5
V.T["final"] = FINAL

FOTOS = {}
SOMBRA = None
CARD_W, CARD_H = 280, 498
CARD_X = [230, 540, 850]
CARD_Y0 = 540


def init():
    global SOMBRA
    A.init()
    for _, _, fotos in RODADAS:
        for nome, _, _ in fotos:
            FOTOS[nome] = Image.open(DRIVE + nome).convert("RGB")
    g = Image.new("L", (1, H))
    for y in range(H):
        g.putpixel((0, y), int(clamp((y - 980) / 380) * 245))
    SOMBRA = Image.new("RGBA", (W, H), A.FUNDO + (255,))
    SOMBRA.putalpha(g.resize((W, H)))


def bump(t):
    """pulso curto em cada batida (0..1)."""
    return math.exp(-((t % BEAT) / 0.08))


def recorte(nome, cx, zoom, saida):
    im = FOTOS[nome]
    h = min(im.height, im.width * 16 / 9) / zoom
    w = h * 9 / 16
    x0 = min(max(cx - w / 2, 0), im.width - w)
    y0 = (im.height - h) * 0.35
    return im.resize(saida, Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))


def brilho(d, cx, cy, r, a):
    V.star(d, cx, cy, r, a)


def numero_circ(d, cx, cy, r, n, a):
    d.ellipse(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), fill=ROSA + (int(255 * a),))
    d.text((cx * S, (cy + r * 0.05) * S), str(n), font=font("pf", int(r * 1.25)), fill=A.FUNDO + (int(255 * a),), anchor="mm")


def flash(out, a):
    if a <= 0.01:
        return
    fl = Image.new("RGBA", (W, H), (255, 236, 236, int(150 * a)))
    out.alpha_composite(fl)


def cena_foto(out, d, gd, t, r, k, nome, cx, leg, a0):
    """vestido em tela cheia: entra deslizando da direita, aproxima na batida."""
    p_in = ease(prog(t, a0, 0.28))
    zoom = 1.0 + 0.07 * prog(t, a0, FOTO) + 0.012 * bump(t - a0)
    ph = recorte(nome, cx, zoom, (W, H)).convert("RGBA")
    ph.alpha_composite(SOMBRA)
    dx = int(W * (1 - p_in))
    out.alpha_composite(ph, (dx, 0)) if dx < W else None
    if dx > 0:
        # sombra na borda de entrada
        sh = Image.new("RGBA", (60, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle((0, 0, 60, H), fill=(0, 0, 0, 90))
        out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)), (max(dx - 60, 0), 0))
    flash(out, 1 - prog(t, a0 + 0.2, 0.18) if t >= a0 + 0.2 else 0)

    # número gigante + legenda
    pn = ease(prog(t, a0 + 0.3, 0.3))
    a = pn * fade(t, a0, a0 + FOTO - 0.15, 0.01, 0.15)
    if a <= 0:
        return
    s = 0.7 + 0.3 * pn + 0.04 * bump(t - a0)
    f = font("pfi", int(430 * s))
    x0, yb = 80, 1500
    d.text((x0 * S, yb * S), str(k + 1), font=f, fill=ROSA + (int(250 * a),), anchor="ls")
    gd.text((x0 * S, yb * S), str(k + 1), font=f, fill=ROSA + (int(200 * a),), anchor="ls")
    al = ease(prog(t, a0 + 0.45, 0.3)) * fade(t, a0, a0 + FOTO - 0.15, 0.01, 0.15)
    lx = 360 + int(30 * (1 - al))
    spaced(d, lx + 150, 1270, f"RODADA {r + 1}", 24, ROSA, al, spacing=0.3)
    line(d, [(lx, 1290), (lx + 300, 1290)], ROSA, 2, 0.6 * al)
    text_parts(d, 1385, [(leg[0], False)], 76, al, x0=lx)
    text_parts(d, 1475, [(leg[1], True)], 76, al, x0=lx, fonts=("pfi", "pfi"))
    for j, (sx, sy, sr) in enumerate(((330, 1110, 20), (120, 1180, 14), (300, 1500, 12))):
        tt = t - a0 - 0.5 - 0.12 * j
        if tt > 0:
            brilho(d, sx, sy, sr * ease(clamp(tt / 0.25)) * (0.8 + 0.2 * math.sin(tt * 9)), a)


def cena_abertura(d, gd, t, r, etq, tit, a0):
    a = fade(t, a0, a0 + ABERT, 0.12, 0.15)
    if a <= 0:
        return
    s = 1.25 - 0.25 * ease(prog(t, a0, 0.3))
    spaced(d, 540, 820, f"RODADA {r + 1}", int(34 * s), ROSA, a, spacing=0.35)
    text_parts(d, 960, tit, int(104 * s), a)
    text_parts(gd, 960, tit, int(104 * s), a * 0.5)
    for k in range(3):
        pk = ease(prog(t, a0 + 0.2 + 0.12 * k, 0.2))
        if pk > 0:
            numero_circ(d, 420 + 120 * k, 1120, 34 * pk, k + 1, a)


def cena_recap(out, d, gd, t, r, etq, fotos, a0):
    a1 = a0 + RECAP
    a = fade(t, a0, a1, 0.2, 0.2)
    if a <= 0:
        return
    spaced(d, 540, 300, f"RODADA {r + 1} · {etq}", 28, ROSA, a, spacing=0.25)
    text_parts(d, 410, [("Qual você ", False), ("escolheria", True), ("?", False)], 80, a)
    # destaque que passa de um vestido para o outro, na batida
    nb = int((t - a0 - 0.75) / BEAT) if t >= a0 + 0.75 else -1
    ativo = nb % 3 if nb >= 0 else -1
    for k, (nome, cx, _) in enumerate(fotos):
        ti = a0 + BEAT * k * 0.5
        pk = ease(prog(t, ti, 0.3))
        if pk <= 0:
            continue
        ak = pk * a
        rot = (k - 1) * 3 * (1 - pk)
        s = (0.85 + 0.15 * pk) * (1.06 if k == ativo else 1.0) * (1 + 0.02 * bump(t) * (k == ativo))
        cw, ch = int(CARD_W * s), int(CARD_H * s)
        ph = recorte(nome, cx, 1.0, (cw, ch)).convert("RGBA")
        m = Image.new("L", (cw * 2, ch * 2), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, cw * 2 - 1, ch * 2 - 1), 36, fill=int(255 * ak))
        ph.putalpha(m.resize((cw, ch), Image.LANCZOS))
        if rot:
            ph = ph.rotate(rot, resample=Image.BICUBIC, expand=True)
        cy = CARD_Y0 + CARD_H // 2 + int(60 * (1 - pk))
        out.alpha_composite(ph, (CARD_X[k] - ph.width // 2, cy - ph.height // 2))
        if k == ativo:
            box = ((CARD_X[k] - cw / 2 - 9) * S, (cy - ch / 2 - 9) * S, (CARD_X[k] + cw / 2 + 9) * S, (cy + ch / 2 + 9) * S)
            d.rounded_rectangle(box, 24 * S, outline=ROSA + (int(255 * ak),), width=int(5 * S))
            gd.rounded_rectangle(box, 24 * S, outline=ROSA + (int(230 * ak),), width=int(14 * S))
        numero_circ(d, CARD_X[k], CARD_Y0 + CARD_H + 75, 38 * (1.15 if k == ativo else 1.0), k + 1, ak)
    ac = ease(prog(t, a0 + 0.75, 0.25)) * a
    sc = 1 + 0.05 * bump(t)
    text_parts(d, 1300, [("Comenta: ", False), ("1, 2 ou 3", True)], int(76 * sc), ac)
    f = font("mont", 34)
    d.text((540 * S, 1385 * S), "Marque a amiga que vai com você", font=f, fill=(225, 216, 216, int(255 * ac)), anchor="mm")
    yb = 1440 + 10 * math.sin((t - a0) * 2 * math.pi / (2 * BEAT))
    line(d, [(540, yb), (540, yb + 34)], ROSA, 3, ac)
    line(d, [(526, yb + 20), (540, yb + 34), (554, yb + 20)], ROSA, 3, ac)


def cena_gancho(out, d, gd, t):
    if t >= HOOK_FIM + 0.2:
        return
    # fotos piscando no ritmo (meia batida cada) por baixo do texto
    todas = [f for _, _, fs in RODADAS for f in fs]
    k = int(t / (BEAT / 2)) % len(todas)
    nome, cx, _ = todas[k]
    ph = recorte(nome, cx, 1.06 - 0.04 * ((t % (BEAT / 2)) / (BEAT / 2)), (W, H)).convert("RGBA")
    a_ph = fade(t, -1, HOOK_FIM - 0.1, 0.01, 0.2)
    escurece = Image.new("RGBA", (W, H), A.FUNDO + (int(150 + 60 * prog(t, 1.5, 1.0)),))
    ph.alpha_composite(escurece)
    ph.putalpha(int(255 * a_ph))
    out.alpha_composite(ph)
    a = fade(t, -1, HOOK_FIM - 0.05, 0.01, 0.2)
    p1 = ease(prog(t, 0.0, 0.25))
    text_parts(d, 860, [("Só pode", False)], int(96 * (0.8 + 0.2 * p1)), a * p1)
    text_parts(d, 975, [("escolher", False)], int(96 * (0.8 + 0.2 * p1)), a * p1)
    pu = prog(t, 1.5, 0.22)
    if pu > 0:
        s = 1.6 - 0.6 * ease(pu) + 0.05 * bump(t)
        text_parts(d, 1180, [("um", True), ("!", False)], int(170 * s), a)
        text_parts(gd, 1180, [("um", True), ("!", False)], int(170 * s), a * 0.6)
        flash(out, (1 - prog(t, 1.5, 0.2)) * 0.8)
    if t >= 2.0:
        al = ease(prog(t, 2.0, 0.3)) * a
        spaced(d, 540, 1330, "QUAL VOCÊ ESCOLHERIA?", 28, ROSA, al, spacing=0.3)


def frame(i):
    t = i / FPS
    out = A.BG.copy()
    txt, d = layer()
    gl, gd = layer()
    cena_gancho(out, d, gd, t)
    for r, (etq, tit, fotos) in enumerate(RODADAS):
        t0 = INI[r]
        cena_abertura(d, gd, t, r, etq, tit, t0)
        for k, (nome, cx, leg) in enumerate(fotos):
            a0 = t0 + ABERT + k * FOTO
            if a0 <= t < a0 + FOTO + (0.3 if k < 2 else 0.0):
                # a próxima foto entra por cima; a anterior fica por baixo até sair
                cena_foto(out, d, gd, t, r, k, nome, cx, leg, a0)
        cena_recap(out, d, gd, t, r, etq, fotos, t0 + ABERT + 3 * FOTO)
    glow = gl.resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(14))
    glow.putalpha(glow.split()[3].point(lambda v: int(v * 0.5)))
    out.alpha_composite(glow)
    V.scene_final(txt, t)
    if t >= FINAL:
        flash(out, (1 - prog(t, FINAL, 0.2)) * 0.6)
    out.alpha_composite(txt.resize((W, H), Image.LANCZOS))
    return out.convert("RGB").tobytes()


SONS = [("whoosh", 0.0, -17), ("impacto", 1.5, -12)]
for _r, _t0 in enumerate(INI):
    SONS.append(("whoosh", _t0, -15))
    for _k in range(3):
        SONS.append(("whoosh", _t0 + ABERT + _k * FOTO, -16))
    SONS.append(("pop", _t0 + ABERT + 3 * FOTO + 0.05, -15))
SONS.append(("ding", FINAL + 0.1, -15))


def main():
    out = sys.argv[1]
    dur = float(sys.argv[2]) if len(sys.argv) > 2 else DUR
    first = int(float(sys.argv[3]) * FPS) if len(sys.argv) > 3 else 0
    ff = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    with Pool(4, initializer=init) as pool:
        for buf in pool.imap(frame, range(first, int(dur * FPS)), chunksize=4):
            ff.stdin.write(buf)
    ff.stdin.close()
    ff.wait()


if __name__ == "__main__":
    main()
