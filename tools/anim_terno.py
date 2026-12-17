"""Flor de Lótus · "Os detalhes de um terno completo" — fotos do Drive + textos da marca, só com música.

Uso: python3 tools/anim_terno.py SAIDA.mp4 [DURACAO] [INICIO]
As fotos nunca têm a cor alterada: só são enquadradas e aproximadas devagar.
Os textos ficam abaixo da foto (nunca sobre rosto).
"""
import subprocess
import sys
from multiprocessing import Pool

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import anim_ajustes as A  # noqa: E402
import anim_ajustes_voz as V  # noqa: E402
from anim_ajustes import FPS, H, ROSA, S, W, ease, fade, layer, line, prog, spaced, text_parts  # noqa: E402

DRIVE = "/home/user/Edi-o-de-v-deo-/assets/flor_lotus/drive/"
DUR = 21.5
FINAL = 18.3
V.T["final"] = FINAL

# moldura da foto (3:4)
# zona segura do Instagram (Reels): nada importante acima de y=250, abaixo de y=1520
# nem à direita de x=930 (botões); grade do perfil corta em 3:4 no centro.
PX0, PY0, PW, PH = 195, 580, 690, 920

# cena: (t0, t1, foto, enquadramento inicial, final (cx, cy, largura), etiqueta, título, linha extra)
CENAS = [
    (0.0, 3.2, "terno_preto_corpo_inteiro_caminhando.jpg", (585, 870, 1170), (585, 800, 1020),
     "FLOR DE LÓTUS · TERNOS", [[("O que vem em um", False)], [("terno ", True), ("completo", True), ("?", False)]], None),
    (3.0, 6.2, "terno_preto_abotoando_sorrindo.jpg", (585, 870, 1170), (570, 1110, 840),
     "01 · O PALETÓ", [[("Caimento ", False), ("ajustado", True)]], None),
    (6.0, 9.2, "terno_preto_forro.jpg", (585, 880, 1120), (440, 1040, 780),
     "02 · POR DENTRO", [[("Forro ", False), ("estampado", True)]], None),
    (9.0, 12.2, "terno_preto_colete_gravata_detalhe.jpg", (585, 900, 1170), (600, 820, 900),
     "03 · O CONJUNTO", [[("Colete ", False), ("e gravata", True)]], None),
    (12.0, 15.2, "terno_preto_punho.jpg", (585, 900, 1170), (530, 1190, 760),
     "04 · O ACABAMENTO", [[("Punho no ", False), ("tamanho certo", True)]], None),
    (15.0, FINAL + 0.2, "terno_preto_corpo_inteiro_caminhando.jpg", (585, 800, 960), (585, 870, 1170),
     "E O MELHOR", [[("Ajustes ", False), ("inclusos", True)]], "no aluguel"),
]

FOTOS = {}
MASK = None
MOLDURA = None


def init():
    global MASK, MOLDURA
    A.init()
    for c in CENAS:
        if c[2] not in FOTOS:
            FOTOS[c[2]] = Image.open(DRIVE + c[2]).convert("RGB")
    m = Image.new("L", (PW * 2, PH * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, PW * 2 - 1, PH * 2 - 1), 48, fill=255)
    MASK = m.resize((PW, PH), Image.LANCZOS)
    # sombra + fio rosé (visual Dourado)
    MOLDURA, md = layer()
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((PX0, PY0 + 14, PX0 + PW, PY0 + PH + 14), 26, fill=(0, 0, 0, 150))
    MOLDURA = sh.filter(ImageFilter.GaussianBlur(18))
    fio, fd = layer()
    fd.rounded_rectangle(((PX0 - 14) * S, (PY0 - 14) * S, (PX0 + PW + 14) * S, (PY0 + PH + 14) * S), 34 * S,
                         outline=ROSA + (110,), width=int(2 * S))
    MOLDURA.alpha_composite(fio.resize((W, H), Image.LANCZOS))


def foto(nome, a, b, p):
    im = FOTOS[nome]
    cx, cy, w = (a[i] + (b[i] - a[i]) * p for i in range(3))
    h = w * PH / PW
    x0 = min(max(cx - w / 2, 0), im.width - w)
    y0 = min(max(cy - h / 2, 0), im.height - h)
    return im.resize((PW, PH), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))


def alpha_cena(t, t0, t1, primeira):
    if primeira:
        return fade(t, -1, t1, 0.01, 0.35)
    return fade(t, t0, t1, 0.4, 0.35)


def frame(i):
    t = i / FPS
    out = A.BG.copy()
    txt, d = layer()
    a_moldura = fade(t, -1, FINAL - 0.1, 0.01, 0.4)
    if a_moldura > 0:
        mo = MOLDURA.copy()
        if a_moldura < 1:
            mo.putalpha(mo.split()[3].point(lambda v: int(v * a_moldura)))
        out.alpha_composite(mo)
    for k, (t0, t1, nome, a, b, etq, linhas, extra) in enumerate(CENAS):
        if not (t0 <= t <= t1 + 0.4):
            continue
        af = alpha_cena(t, t0, t1, k == 0)
        if af <= 0:
            continue
        p = ease(prog(t, t0, t1 - t0 + 0.4)) * 0.6 + prog(t, t0, t1 - t0 + 0.4) * 0.4
        ph = foto(nome, a, b, p).convert("RGBA")
        ph.putalpha(MASK.point(lambda v: int(v * af)))
        out.alpha_composite(ph, (PX0, PY0))
        # textos (entram um pouco depois da foto, sobem de leve)
        at = fade(t, t0 + (0.15 if k == 0 else 0.3), t1 - 0.05, 0.35, 0.3)
        if at <= 0:
            continue
        dy = int(18 * (1 - ease(prog(t, t0 + 0.3, 0.45))))
        spaced(d, 540, 300 + dy, etq, 28, ROSA, at, spacing=0.25)
        line(d, [(470, 326 + dy), (610, 326 + dy)], ROSA, 2, 0.6 * at)
        if len(linhas) == 2:
            text_parts(d, 425 + dy, linhas[0], 72, at)
            text_parts(d, 520 + dy, linhas[1], 84, at)
        else:
            tam = 88
            while tam > 60 and sum(d.textlength(tx, font=A.font("pfi" if hl else "pf", tam)) for tx, hl in linhas[0]) > 740 * S:
                tam -= 2
            text_parts(d, 445 + dy, linhas[0], tam, at)
        if extra:
            ae = fade(t, t0 + 0.8, t1 - 0.05, 0.35, 0.3)
            text_parts(d, 525 + dy, [(extra, False)], 46, ae, fonts=("pfi", "pfi"))
    V.scene_final(txt, t)
    out.alpha_composite(txt.resize((W, H), Image.LANCZOS))
    return out.convert("RGB").tobytes()


SONS = [("whoosh", c[0], -17) for c in CENAS] + [("ding", FINAL + 0.2, -16)]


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
