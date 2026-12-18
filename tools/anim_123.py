"""Flor de Lótus · Reel "Qual você escolheria? 1, 2 ou 3" — fotos do Drive + textos da marca, só música.

Duas rodadas de 3 vestidos. Cada vestido aparece em tela cheia com o número; depois os 3 lado a lado
com "Comenta: 1, 2 ou 3?". Margens do Instagram: nada importante acima de y=250 nem abaixo de y=1520.
Fotos sem alteração de cor; textos só na faixa de baixo (nunca sobre rosto).

Uso: python3 tools/anim_123.py SAIDA.mp4 [DURACAO] [INICIO]
"""
import subprocess
import sys
from multiprocessing import Pool

from PIL import Image, ImageDraw

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import anim_ajustes as A  # noqa: E402
import anim_ajustes_voz as V  # noqa: E402
from anim_ajustes import (BRANCO, FPS, H, ROSA, S, W, clamp, ease, fade, font, layer, line,  # noqa: E402
                          prog, spaced, text_parts)

DRIVE = "/home/user/Edi-o-de-v-deo-/assets/flor_lotus/drive/"

# rodadas: (etiqueta, [(foto, centro x, legenda), ...])
RODADAS = [
    ("MADRINHA DE VERDE", [
        ("vestido_verde_brilho_fenda.jpg", 585, [("Brilho e ", False), ("fenda", True)]),
        ("vestido_verde_esmeralda_bordado.jpg", 585, [("Bordado ", False), ("esmeralda", True)]),
        ("vestido_verde_oliva_cetim.jpg", 560, [("Cetim ", False), ("drapeado", True)]),
    ]),
    ("FESTA À NOITE", [
        ("vestido_azul_marinho_ombro_a_ombro.jpg", 585, [("Ombro a ", False), ("ombro", True)]),
        ("vestido_preto_sereia.jpg", 585, [("Sereia ", False), ("clássico", True)]),
        ("vestido_bronze_cetim.jpg", 360, [("Cetim ", False), ("bronze", True)]),
    ]),
]
HOOK_FIM = 2.6
FOTO_DUR = 2.0
RECAP_DUR = 2.7
INICIOS = []
_t = HOOK_FIM
for _ in RODADAS:
    INICIOS.append(_t)
    _t += 3 * FOTO_DUR + RECAP_DUR
FINAL = _t
DUR = FINAL + 3.4
V.T["final"] = FINAL

FOTOS = {}
SOMBRA = None
CARD_W, CARD_H = 280, 498
CARD_X = [230, 540, 850]
CARD_Y0 = 520


def init():
    global SOMBRA
    A.init()
    for _, fotos in RODADAS:
        for nome, _, _ in fotos:
            FOTOS[nome] = Image.open(DRIVE + nome).convert("RGB")
    g = Image.new("L", (1, H))
    for y in range(H):
        g.putpixel((0, y), int(clamp((y - 950) / 400) * 240))
    SOMBRA = Image.new("RGBA", (W, H), A.FUNDO + (255,))
    SOMBRA.putalpha(g.resize((W, H)))


def recorte(nome, cx, zoom, saida):
    """Recorte 9:16 centrado em cx; zoom>1 aproxima. saida = (largura, altura)."""
    im = FOTOS[nome]
    h = min(im.height, im.width * 16 / 9) / zoom
    w = h * 9 / 16
    x0 = min(max(cx - w / 2, 0), im.width - w)
    y0 = (im.height - h) * 0.35
    return im.resize(saida, Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))


def numero(d, cx, cy, r, n, a, cheio=True):
    if cheio:
        d.ellipse(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), fill=ROSA + (int(255 * a),))
        col = A.FUNDO
    else:
        d.ellipse(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), outline=ROSA + (int(255 * a),), width=int(3 * S))
        col = ROSA
    d.text((cx * S, (cy + r * 0.05) * S), str(n), font=font("pf", int(r * 1.25)), fill=col + (int(255 * a),), anchor="mm")


def cards(out, d, t, fotos, t0, t1, destaque_numeros=True):
    """3 fotos lado a lado, entrando uma a uma."""
    for k, (nome, cx, _) in enumerate(fotos):
        ti = t0 + 0.15 * k
        a = fade(t, ti, t1, 0.3, 0.3)
        if a <= 0:
            continue
        s = 0.9 + 0.1 * ease(prog(t, ti, 0.35))
        cw, ch = int(CARD_W * s), int(CARD_H * s)
        ph = recorte(nome, cx, 1.0, (cw, ch)).convert("RGBA")
        m = Image.new("L", (cw * 2, ch * 2), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, cw * 2 - 1, ch * 2 - 1), 36, fill=int(255 * a))
        ph.putalpha(m.resize((cw, ch), Image.LANCZOS))
        cy = CARD_Y0 + CARD_H // 2
        out.alpha_composite(ph, (CARD_X[k] - cw // 2, cy - ch // 2))
        d.rounded_rectangle(((CARD_X[k] - cw / 2 - 8) * S, (cy - ch / 2 - 8) * S,
                             (CARD_X[k] + cw / 2 + 8) * S, (cy + ch / 2 + 8) * S), 24 * S,
                            outline=ROSA + (int(110 * a),), width=int(2 * S))
        if destaque_numeros:
            numero(d, CARD_X[k], CARD_Y0 + CARD_H + 70, 38, k + 1, a)


def frame(i):
    t = i / FPS
    out = A.BG.copy()
    txt, d = layer()

    # gancho: os 3 primeiros vestidos + "Só pode escolher um!"
    if t < HOOK_FIM + 0.35:
        a = fade(t, -1, HOOK_FIM, 0.01, 0.3)
        sc = 0.92 + 0.08 * ease(prog(t, 0.0, 0.25))
        text_parts(d, 330, [("Só pode escolher", False)], int(76 * sc), a)
        text_parts(d, 440, [("um", True), ("!", False)], int(104 * sc), a)
        cards(out, d, t, RODADAS[0][1], 0.1, HOOK_FIM, True)
        spaced(d, 540, 1250, RODADAS[0][0], 30, ROSA, a * ease(prog(t, 0.6, 0.3)), spacing=0.25)

    for r, (etq, fotos) in enumerate(RODADAS):
        t0 = INICIOS[r]
        # cada vestido em tela cheia
        for k, (nome, cx, leg) in enumerate(fotos):
            a0, a1 = t0 + k * FOTO_DUR, t0 + (k + 1) * FOTO_DUR
            if not (a0 <= t <= a1 + 0.3):
                continue
            af = fade(t, a0, a1, 0.25, 0.25)
            ph = recorte(nome, cx, 1.0 + 0.08 * prog(t, a0, FOTO_DUR + 0.3), (W, H)).convert("RGBA")
            ph.alpha_composite(SOMBRA)
            ph.putalpha(int(255 * af))
            out.alpha_composite(ph)
            at = fade(t, a0 + 0.1, a1, 0.25, 0.25)
            dy = 16 * (1 - ease(prog(t, a0 + 0.1, 0.35)))
            spaced(d, 540, 1170 + dy, f"RODADA {r + 1} · {etq}", 26, ROSA, at, spacing=0.25)
            pn = ease(prog(t, a0 + 0.15, 0.3))
            numero(d, 540, 1290 + dy, 62 * (0.6 + 0.4 * pn), k + 1, at * pn)
            text_parts(d, 1455 + dy, leg, 72, at)
        # os 3 juntos
        r0, r1 = t0 + 3 * FOTO_DUR, t0 + 3 * FOTO_DUR + RECAP_DUR
        if r0 - 0.05 <= t <= r1 + 0.35:
            a = fade(t, r0, r1, 0.3, 0.3)
            spaced(d, 540, 300, f"RODADA {r + 1} · {etq}", 28, ROSA, a, spacing=0.25)
            text_parts(d, 410, [("Qual você ", False), ("escolheria", True), ("?", False)], 80, a)
            cards(out, d, t, fotos, r0, r1, True)
            ac = fade(t, r0 + 0.5, r1, 0.3, 0.3)
            text_parts(d, 1290, [("Comenta: ", False), ("1, 2 ou 3", True)], 76, ac)
            f = font("mont", 34)
            d.text((540 * S, 1375 * S), "Marque a amiga que vai com você", font=f,
                   fill=(220, 212, 212, int(255 * ac)), anchor="mm")

    V.scene_final(txt, t)
    out.alpha_composite(txt.resize((W, H), Image.LANCZOS))
    return out.convert("RGB").tobytes()


SONS = [("whoosh", 0.0, -16), ("pop", 0.2, -15)]
for _r, _t0 in enumerate(INICIOS):
    for _k in range(3):
        SONS.append(("whoosh", _t0 + _k * FOTO_DUR, -17))
    SONS.append(("pop", _t0 + 3 * FOTO_DUR + 0.1, -15))
    SONS.append(("tique", _t0 + 3 * FOTO_DUR + 0.75, -15))
SONS.append(("ding", FINAL + 0.2, -16))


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
