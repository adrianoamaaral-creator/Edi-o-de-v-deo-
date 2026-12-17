"""Flor de Lótus · "Os detalhes de um terno completo" — estilo 3: desenho animado + foto real.

Cada detalhe começa no desenho do terno (traço branco, parte em rosé) e depois mostra a foto real em tela cheia.
Só música + efeitos. Margens do Instagram: nada importante acima de y=250, abaixo de y=1520, nem à direita de x=930.
Fotos sem alteração de cor; textos nunca sobre rosto (só na faixa de baixo).

Uso: python3 tools/anim_terno.py SAIDA.mp4 [DURACAO] [INICIO]
"""
import math
import subprocess
import sys
from multiprocessing import Pool

from PIL import Image, ImageFilter

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import anim_ajustes as A  # noqa: E402
import anim_ajustes_voz as V  # noqa: E402
from anim_ajustes import (BRANCO, FPS, H, ROSA, S, W, clamp, ease, fade, font, layer, line,  # noqa: E402
                          partial, prog, quad, seg, spaced, text_parts)

DRIVE = "/home/user/Edi-o-de-v-deo-/assets/flor_lotus/drive/"
DUR = 25.5
FINAL = 20.95
V.T["final"] = FINAL
DESENHO_FIM = 1.4  # dentro de cada detalhe: até aqui é desenho, depois foto


def tf2(pts):
    return [(540 + (x - 330) * 1.2, 545 + (y - 474) * 1.2) for x, y in pts]


# partes extras do desenho para este vídeo
PARTES = {
    "paleto": [seg((305, 560), (318, 602), (298, 622), (330, 760)),
               seg((355, 560), (342, 602), (362, 622), (330, 760))],
    "forro": [seg((x, y - 9), (x + 9, y), (x, y + 9), (x - 9, y), (x, y - 9))
              for x in (268, 290) for y in (660, 700, 740, 780, 820)],
    "colete": [seg((316, 612), (330, 712), (344, 612)),
               seg((316, 612), (318, 740)), seg((344, 612), (342, 740))],
    "punho": A.TERNO["punho"],
}

# detalhes: (início, parte, foto, enquadramento inicial e final (cx, cy, largura), etiqueta, título)
DET = [
    (3.85, "paleto", "terno_preto_abotoando_sorrindo.jpg", (585, 880, 960), (580, 1000, 760),
     "01 · O PALETÓ", [("Caimento ", False), ("ajustado", True)]),
    (7.45, "forro", "terno_preto_forro.jpg", (585, 860, 960), (420, 950, 760),
     "02 · POR DENTRO", [("Forro ", False), ("estampado", True)]),
    (11.1, "colete", "terno_preto_colete_gravata_detalhe.jpg", (585, 1000, 800), (600, 1240, 560),
     "03 · O CONJUNTO", [("O ", False), ("colete", True)]),
    (13.8, "punho", "terno_preto_punho.jpg", (585, 1000, 900), (520, 1300, 560),
     "04 · O ACABAMENTO", [("Punho no ", False), ("tamanho certo", True)]),
]
FIM_DET = 16.85
ULT_FOTO = 18.05  # "todos os ajustes"
# tempos presos à narração: (parte acende, entra a foto, fim do detalhe)
TEMPOS = {"paleto": (4.6, 5.35, 7.45), "forro": (8.5, 8.85, 11.1),
          "colete": (11.45, 12.2, 13.8), "punho": (14.05, 14.9, 16.85)}
ULT = (FIM_DET, "terno_preto_corpo_inteiro_caminhando.jpg", (585, 960, 760), (585, 869, 960))
# abertura: foto de impacto antes das ilustrações
HOOK = (0.0, 3.5, "terno_preto_corpo_inteiro_caminhando.jpg", (585, 869, 960), (585, 760, 760))

FOTOS = {}
SOMBRA = None


def init():
    global SOMBRA
    A.init()
    for nome in [d[2] for d in DET] + [ULT[1], HOOK[2]]:
        if nome not in FOTOS:
            FOTOS[nome] = Image.open(DRIVE + nome).convert("RGB")
    g = Image.new("L", (1, H))
    for y in range(H):
        g.putpixel((0, y), int(clamp((y - 1000) / 420) * 235))
    SOMBRA = Image.new("RGBA", (W, H), A.FUNDO + (255,))
    SOMBRA.putalpha(g.resize((W, H)))


def foto(nome, a, b, p):
    im = FOTOS[nome]
    cx, cy, w = (a[i] + (b[i] - a[i]) * p for i in range(3))
    h = w * H / W
    x0 = min(max(cx - w / 2, 0), im.width - w)
    y0 = min(max(cy - h / 2, 0), im.height - h)
    return im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h)).convert("RGBA")


def desenho(d, gd, t):
    """Terno desenhado; partes já mostradas ficam rosé."""
    a = fade(t, -1, FINAL - 0.3, 0.01, 0.3)
    if a <= 0:
        return
    p = ease(prog(t, 3.25, 1.0))
    for pts in A.TERNO["base"]:
        line(d, partial(tf2(pts), p), BRANCO, 3.2, 0.92 * a)
    pb = ease(prog(t, 4.0, 0.3))
    for bx, by in A.BOTOES:
        (x, y), = tf2([(bx, by)])
        r = 6 * S
        d.ellipse((x * S - r, y * S - r, x * S + r, y * S + r), outline=BRANCO + (int(230 * pb * a),), width=int(2.4 * S))
    for t0, nome, *_ in DET:
        ti = TEMPOS[nome][0]
        hp = prog(t, ti, 0.5)
        if hp <= 0:
            continue
        ativo = t < TEMPOS[nome][2]
        pulse = 1 + 0.6 * math.sin(math.pi * clamp((t - ti) / 0.6)) if t - ti < 0.6 else 1
        for pts in PARTES[nome]:
            pp = partial(tf2(pts), ease(hp))
            line(d, pp, ROSA, (5.5 if ativo else 3.6) * pulse, a)
            if ativo:
                line(gd, pp, ROSA, 16 * pulse, 0.9 * a)


def textos_desenho(d, t):
    # gancho
    # (agora o gancho fica sobre a foto de abertura, em camada_foto)
    # etiqueta de cada detalhe na fase do desenho
    for k, (t0, nome, _, _, _, etq, tit) in enumerate(DET):
        a = fade(t, t0, TEMPOS[nome][1] + 0.2, 0.3, 0.3)
        if a > 0:
            up = 14 * (1 - ease(prog(t, t0, 0.3)))
            spaced(d, 540, 330 + up, etq, 30, ROSA, a, spacing=0.25)
            text_parts(d, 435 + up, tit, 76, a)
    # "E o melhor:" antes da última foto
    a = fade(t, FIM_DET, ULT_FOTO + 0.2, 0.3, 0.3)
    if a > 0:
        text_parts(d, 330, [("E o ", False), ("melhor", True), (":", False)], 76, a, fonts=("pf6", "pf6i"))


def camada_foto(t):
    """Foto em tela cheia + texto embaixo. Devolve (imagem RGBA 1x, alpha) ou None."""
    cenas = [(TEMPOS[p][1], TEMPOS[p][2], nm, a, b, etq, tit, None) for t0, p, nm, a, b, etq, tit in DET]
    cenas.append((ULT_FOTO, FINAL, ULT[1], ULT[2], ULT[3], "E O MELHOR",
                  [("Ajustes ", False), ("inclusos", True)], "no aluguel"))
    cenas.insert(0, (HOOK[0], HOOK[1], HOOK[2], HOOK[3], HOOK[4], "FLOR DE LÓTUS · TERNOS", None, None))
    for t0, t1, nome, a, b, etq, tit, extra in cenas:
        if not (t0 <= t <= t1 + 0.05):
            continue
        gancho = tit is None
        af = fade(t, -1 if gancho else t0, t1, 0.01 if gancho else 0.35, 0.3)
        if af <= 0:
            return None
        ph = foto(nome, a, b, ease(prog(t, t0, t1 - t0 + 0.3)) if gancho else prog(t, t0, t1 - t0))
        ph.alpha_composite(SOMBRA)
        tl, d = layer()
        at = fade(t, t0 + 0.25, t1, 0.35, 0.3) if not gancho else fade(t, -1, t1, 0.01, 0.25)
        dy = 18 * (1 - ease(prog(t, t0 + 0.25, 0.45)))
        spaced(d, 540, 1290 + dy, etq, 28, ROSA, at, spacing=0.25)
        line(d, [(470, 1318 + dy), (610, 1318 + dy)], ROSA, 2, 0.7 * at)
        if gancho:
            text_parts(d, 1390 + dy, [("O que vem em um", False)], 74, at)
            text_parts(d, 1490 + dy, [("terno ", True), ("completo", True), ("?", False)], 96, at)
            ph.alpha_composite(tl.resize((W, H), Image.LANCZOS))
            if af < 1:
                ph.putalpha(ph.split()[3].point(lambda v: int(v * af)))
            return ph
        tam = 88
        while tam > 60 and sum(d.textlength(tx, font=font("pfi" if hl else "pf", tam)) for tx, hl in tit) > 820 * S:
            tam -= 2
        text_parts(d, 1430 + dy, tit, tam, at)
        if extra:
            ae = fade(t, t0 + 0.7, t1, 0.35, 0.3)
            text_parts(d, 1505 + dy, [(extra, False)], 50, ae, fonts=("pfi", "pfi"))
        ph.alpha_composite(tl.resize((W, H), Image.LANCZOS))
        if af < 1:
            ph.putalpha(ph.split()[3].point(lambda v: int(v * af)))
        return ph
    return None


def frame(i):
    t = i / FPS
    base, d = layer()
    gl, gd = layer()
    desenho(d, gd, t)
    textos_desenho(d, t)
    small = base.resize((W, H), Image.LANCZOS)
    glow = gl.resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(12))
    glow.putalpha(glow.split()[3].point(lambda v: int(v * 0.55)))
    out = A.BG.copy()
    out.alpha_composite(glow)
    out.alpha_composite(small)
    ph = camada_foto(t)
    if ph is not None:
        out.alpha_composite(ph)
    if t >= FINAL:
        fin, _ = layer()
        V.scene_final(fin, t)
        out.alpha_composite(fin.resize((W, H), Image.LANCZOS))
    return out.convert("RGB").tobytes()


SONS = [("whoosh", 0.0, -16), ("whoosh", HOOK[1] - 0.25, -17)]
for _hl, _ph, _fim in TEMPOS.values():
    SONS += [("pop", _hl + 0.05, -15), ("whoosh", _ph - 0.1, -17)]
SONS += [("whoosh", ULT_FOTO - 0.1, -17), ("ding", FINAL + 0.2, -16)]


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
