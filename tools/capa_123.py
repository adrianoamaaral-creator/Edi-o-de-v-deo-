"""Capa do Reel "1, 2 ou 3" (1080x1920). Tudo o que importa fica no centro 3:4 (y 240–1680), que é o que
aparece na grade do perfil. Uso: python3 tools/capa_123.py SAIDA.png
"""
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import anim_ajustes as A  # noqa: E402
import anim_ajustes_voz as V  # noqa: E402
from anim_ajustes import H, ROSA, S, W, font, layer, line, spaced, text_parts  # noqa: E402

DRIVE = "/home/user/Edi-o-de-v-deo-/assets/flor_lotus/drive/"
FOTOS = [("vestido_verde_esmeralda_bordado.jpg", 585, 0.30),
         ("vestido_azul_marinho_ombro_a_ombro.jpg", 600, 0.22),
         ("vestido_bronze_cetim.jpg", 330, 0.25)]
PW, PH, GAP, Y0 = 318, 900, 18, 600


def faixa(nome, cx, ytop):
    im = Image.open(DRIVE + nome).convert("RGB")
    h = im.height * 0.92
    w = h * PW / PH
    if w > im.width:
        w = im.width
        h = w * PH / PW
    x0 = min(max(cx - w / 2, 0), im.width - w)
    y0 = (im.height - h) * ytop
    return im.resize((PW, PH), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h))


def main():
    A.init()
    out = A.BG.copy()
    txt, d = layer()
    gl, gd = layer()
    x = (W - (3 * PW + 2 * GAP)) // 2
    for k, (nome, cx, yt) in enumerate(FOTOS):
        ph = faixa(nome, cx, yt).convert("RGBA")
        m = Image.new("L", (PW * 2, PH * 2), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, PW * 2 - 1, PH * 2 - 1), 40, fill=255)
        ph.putalpha(m.resize((PW, PH), Image.LANCZOS))
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((x, Y0 + 14, x + PW, Y0 + PH + 14), 20, fill=(0, 0, 0, 170))
        out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
        out.alpha_composite(ph, (x, Y0))
        # degradê embaixo de cada foto para o número
        g = Image.new("L", (1, PH))
        for yy in range(PH):
            g.putpixel((0, yy), int(max(0, (yy - PH * 0.62) / (PH * 0.38)) * 230))
        dk = Image.new("RGBA", (PW, PH), A.FUNDO + (255,))
        dk.putalpha(Image.composite(g.resize((PW, PH)), Image.new("L", (PW, PH), 0), m.resize((PW, PH))))
        out.alpha_composite(dk, (x, Y0))
        d.rounded_rectangle(((x - 7) * S, (Y0 - 7) * S, (x + PW + 7) * S, (Y0 + PH + 7) * S), 26 * S,
                            outline=ROSA + (120,), width=int(2 * S))
        n = str(k + 1)
        f = font("pfi", 230)
        d.text(((x + PW / 2) * S, (Y0 + PH - 30) * S), n, font=f, fill=ROSA + (255,), anchor="ms")
        gd.text(((x + PW / 2) * S, (Y0 + PH - 30) * S), n, font=f, fill=ROSA + (210,), anchor="ms")
        x += PW + GAP

    spaced(d, 540, 318, "FLOR DE LÓTUS · QUAL VOCÊ ESCOLHERIA?", 26, ROSA, 1, spacing=0.25)
    line(d, [(440, 345), (640, 345)], ROSA, 2, 0.7)
    text_parts(d, 455, [("Só pode escolher ", False), ("um", True), ("!", False)], 84, 1)
    text_parts(gd, 455, [("um", True)], 84, 0.0)
    text_parts(d, 1610, [("Comenta: ", False), ("1, 2 ou 3", True)], 64, 1)
    for sx, sy, r in ((118, 560, 20), (965, 548, 16), (950, 1560, 14), (130, 1590, 12)):
        V.star(d, sx, sy, r, 1)

    glow = gl.resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(14))
    glow.putalpha(glow.split()[3].point(lambda v: int(v * 0.55)))
    out.alpha_composite(glow)
    out.alpha_composite(txt.resize((W, H), Image.LANCZOS))
    out.convert("RGB").save(sys.argv[1], quality=95)


if __name__ == "__main__":
    main()
