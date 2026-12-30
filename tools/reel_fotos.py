"""Reels a partir de fotos (Ken Burns + legendas no estilo do perfil + encerramento padrão).
Uso: reel_fotos.py {dia_noite|detalhes_terno|madrinhas|loja_completa|natal|natal_loja|natal_vozes|natal_dueto} SAIDA.mp4 [--preview DIR]"""
import sys, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fl_outro

NOME, OUT = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "..", "assets"); FD = os.path.join(A, "fonts")
PH = os.path.join(A, "flor_de_lotus", "drive")
W, H, FPS, XF = 1080, 1920, 30, 0.35
WHITE = (252, 248, 244)

def corm(sz, w=400, it=False):
    f = ImageFont.truetype(os.path.join(FD, "CormorantGaramond-Italic[wght].ttf" if it else "CormorantGaramond[wght].ttf"), sz)
    f.set_variation_by_axes([w]); return f
def script(s): return ImageFont.truetype(os.path.join(FD, "GreatVibes-Regular.ttf"), s)
def inter(s, b=False): return ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{'SemiBold' if b else 'Medium'}.otf", s)
def ease(t): t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3
def spaced(d, y, t, f, col, sp):
    tw = sum(d.textlength(c, font=f) + sp for c in t) - sp; x = W / 2 - tw / 2
    for c in t: d.text((x, y), c, font=f, fill=col); x += d.textlength(c, font=f) + sp

# ---------- estilos de texto: cada um devolve uma lista de linhas (y, desenhar) ----------
NATAL = NOME.startswith("natal") or NOME == "ano_novo"
MASC = NOME not in ("madrinhas", "loja_completa", "natal", "natal_loja", "natal_vozes", "natal_dueto", "ano_novo", "mae_noivos")
ACC = (214, 184, 128) if MASC else (238, 214, 168)   # dourado
KICK = (214, 184, 128) if MASC else (240, 184, 182)  # pequeno texto em caixa alta

def layer(lines, y0):
    """lines: [(tipo, texto)] -> camada RGBA com sombra, ancorada a partir de y0"""
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); y = y0
    for kind, t in lines:
        if kind == "kick": spaced(d, y, t, inter(25), KICK + (255,), 10); y += 70
        elif kind == "script": y += 150; d.text((W / 2, y), t, font=script(170), fill=ACC + (255,), anchor="ms"); y += 30
        elif kind == "script_big": y += 200; d.text((W / 2 - 15, y), t, font=script(220), fill=ACC + (255,), anchor="ms"); y += 30
        elif kind == "title": y += 104; d.text((W / 2, y), t, font=corm(104, 500), fill=WHITE + (255,), anchor="ms"); y += 26
        elif kind == "title_acc": y += 104; d.text((W / 2, y), t, font=corm(104, 600, True), fill=ACC + (255,), anchor="ms"); y += 26
        elif kind == "sub": y += 56; d.text((W / 2, y), t, font=corm(54, 500, True), fill=WHITE + (245,), anchor="ms"); y += 22
        elif kind == "gap": y += int(t)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh.putalpha(L.getchannel("A").filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.65)))
    sh.alpha_composite(L); return sh, y

# ---------- roteiros: (foto, duração, (cx, cy, h) início, (cx, cy, h) fim, linhas, y do texto) ----------
# cx, cy em fração da foto; h = altura do recorte em fração da altura da foto (largura = h * 9/16)
SPECS = {
 "dia_noite": [
  ("offwhite_corpo", 3.4, (.50, .50, 1.0), (.50, .40, .78), [("kick", "GUIA DO TRAJE"), ("title", "Casamento"), ("title_acc", "de dia ou de noite?"), ("sub", "qual terno escolher")], 1180),
  ("terno_preto_andando", 3.0, (.50, .48, .95), (.50, .42, .80), [("kick", "À NOITE"), ("title", "Terno preto"), ("sub", "clássico e elegante para"), ("sub", "cerimônias à noite")], 1190),
  ("terno_preto_olhar", 2.8, (.50, .55, .95), (.48, .45, .78), [("kick", "À NOITE"), ("title", "Três peças"), ("sub", "o colete deixa o visual"), ("sub", "ainda mais formal")], 1190),
  ("terno_preto_sorriso", 2.8, (.50, .50, .90), (.50, .45, .75), [("kick", "DICA"), ("title", "Gravata vinho"), ("sub", "ou estampa discreta para"), ("sub", "completar o preto")], 1190),
  ("offwhite_corpo", 3.0, (.50, .55, .95), (.50, .45, .80), [("kick", "DE DIA"), ("title", "Off-white"), ("sub", "leve e sofisticado para"), ("sub", "casamentos de dia")], 1190),
  ("offwhite_forro", 2.8, (.55, .50, .95), (.62, .42, .72), [("kick", "DE DIA"), ("title", "Tons claros"), ("sub", "perfeitos para cerimônias"), ("sub", "ao ar livre")], 1190),
  ("bege_loja", 2.8, (.50, .45, .80), (.50, .40, .66), [("kick", "AO ENTARDECER"), ("title", "Bege"), ("sub", "elegante do pôr do sol"), ("sub", "até a festa")], 1190),
  ("offwhite_colete", 3.2, (.50, .45, .85), (.50, .38, .70), [("kick", "NA DÚVIDA?"), ("title", "A gente te ajuda"), ("sub", "a escolher o traje certo"), ("sub", "para o seu evento")], 1170),
 ],
 "detalhes_terno": [
  ("terno_preto_forro", 3.2, (.50, .50, 1.0), (.45, .50, .85), [("kick", "FLOR DE LÓTUS · TRAJES"), ("title", "Os detalhes"), ("title_acc", "do terno"), ("sub", "que fazem a diferença")], 1150),
  ("terno_preto_forro", 2.8, (.32, .60, .62), (.30, .66, .48), [("kick", "DETALHE 01"), ("title", "O forro"), ("sub", "estampado: charme por dentro")], 1270),
  ("terno_preto_colete", 2.8, (.50, .55, .80), (.50, .62, .60), [("kick", "DETALHE 02"), ("title", "Os botões"), ("sub", "acabamento em tom madeira")], 1270),
  ("terno_preto_olhar", 2.8, (.45, .62, .62), (.42, .68, .46), [("kick", "DETALHE 03"), ("title", "O punho"), ("sub", "a camisa sempre à mostra")], 1270),
  ("terno_preto_sorriso", 2.8, (.60, .48, .62), (.64, .50, .46), [("kick", "DETALHE 04"), ("title", "O lenço"), ("sub", "o toque final no bolso")], 1270),
  ("terno_preto_colete", 2.8, (.50, .35, .70), (.50, .30, .52), [("kick", "DETALHE 05"), ("title", "A gravata"), ("sub", "nó alinhado, estampa discreta")], 1270),
  ("offwhite_colete", 2.8, (.50, .38, .70), (.50, .34, .55), [("kick", "DETALHE 06"), ("title", "O colete"), ("sub", "três peças, elegância completa")], 1270),
  ("offwhite_forro", 3.0, (.62, .40, .70), (.66, .36, .55), [("kick", "DETALHE 07"), ("title", "Forro acetinado"), ("sub", "caimento e conforto")], 1270),
 ],
 "madrinhas": [
  ("madrinha_azul_dourado", 3.4, (.50, .50, 1.0), (.50, .40, .80), [("script_big", "Madrinhas"), ("title", "a noiva escolhe a cor"), ("sub", "você escolhe o modelo")], 1060),
  ("manequins_azul", 3.6, (.22, .50, 1.0), (.78, .50, 1.0), [("kick", "PALETA AZUL-MARINHO"), ("script", "Mesma cor,"), ("sub", "modelos diferentes")], 1200),
  ("manequins_azul", 2.2, (.16, .45, .78), (.16, .43, .70), [("kick", "AZUL-MARINHO"), ("script", "Paetê"), ("sub", "brilho para a noite")], 1270),
  ("manequins_azul", 2.2, (.32, .50, .82), (.32, .48, .74), [("kick", "AZUL-MARINHO"), ("script", "Manga em tule"), ("sub", "romântico e delicado")], 1270),
  ("manequins_azul", 2.2, (.52, .48, .82), (.52, .46, .74), [("kick", "AZUL-MARINHO"), ("script", "Glitter"), ("sub", "cintilante na medida")], 1270),
  ("manequins_azul", 2.2, (.76, .50, .85), (.76, .48, .77), [("kick", "AZUL-MARINHO"), ("script", "Ombro a ombro"), ("sub", "com fenda e manga em tule")], 1270),
  ("manequins_verde", 3.6, (.30, .40, .70), (.70, .40, .70), [("kick", "PALETA VERDE"), ("script", "Mesma cor,"), ("sub", "estilos para cada madrinha")], 1200),
  ("manequins_verde", 2.2, (.16, .45, .55), (.16, .44, .50), [("kick", "VERDE"), ("script", "Cetim"), ("sub", "frente única e caimento fluido")], 1270),
  ("manequins_verde", 2.2, (.38, .45, .55), (.38, .44, .50), [("kick", "VERDE"), ("script", "Recorte"), ("sub", "cintura à mostra com brilho")], 1270),
  ("manequins_verde", 2.2, (.59, .45, .55), (.59, .44, .50), [("kick", "VERDE"), ("script", "Babados"), ("sub", "decote V e movimento")], 1270),
  ("manequins_verde", 2.2, (.83, .45, .55), (.83, .44, .50), [("kick", "VERDE"), ("script", "Manga em tule"), ("sub", "ombro a ombro com brilho")], 1270),
  ("loja_cores", 3.4, (.30, .45, .85), (.60, .45, .85), [("kick", "NA FLOR DE LÓTUS"), ("script", "Todas as cores"), ("sub", "e modelos para cada madrinha")], 1200),
 ],
 "loja_completa": [
  ("../vitrine_vestidos", 3.6, (.50, .48, 1.0), (.50, .42, .82), [("kick", "CRISTALINA · GOIÁS"), ("script", "Você encontrou"), ("title", "a loja completa"), ("sub", "para o seu traje de festa")], 1020),
  ("loja_cores", 3.2, (.25, .45, 1.0), (.75, .45, 1.0), [("kick", "VESTIDOS DE FESTA"), ("script", "Todas as cores"), ("sub", "e modelos para cada ocasião")], 1200),
  ("manequins_azul", 3.0, (.30, .48, 1.0), (.70, .48, 1.0), [("kick", "MADRINHAS"), ("script", "Cor da noiva"), ("sub", "vários modelos na mesma paleta")], 1200),
  ("madrinha_azul_dourado", 2.8, (.50, .45, .95), (.50, .38, .78), [("kick", "FORMATURAS E CASAMENTOS"), ("script", "Brilho e elegância"), ("sub", "para convidadas e formandas")], 1200),
  ("manequins_verde", 2.8, (.70, .42, .80), (.35, .42, .80), [("kick", "DO CETIM AO PAETÊ"), ("script", "Do seu jeito"), ("sub", "longos, fluidos e com brilho")], 1200),
  ("terno_preto_andando", 2.8, (.50, .48, .95), (.50, .40, .78), [("kick", "PARA ELES"), ("title", "Ternos completos"), ("sub", "com colete, gravata e acessórios")], 1200),
  ("bege_loja", 2.8, (.50, .45, .85), (.50, .38, .68), [("kick", "DE DIA OU DE NOITE"), ("title", "Do clássico ao claro"), ("sub", "o traje certo para o evento")], 1200),
  ("loja_cores", 3.4, (.50, .48, .80), (.50, .46, 1.0), [("kick", "FLOR DE LÓTUS"), ("script", "Tudo num só lugar"), ("sub", "venha provar o seu")], 1200),
 ],
 "natal": [
  ("img_8612", 4.4, (.42, .50, 1.0), (.40, .40, .78), [("kick", "FLOR DE LÓTUS · 2026"), ("script_big", "Gratidão"), ("sub", "por um ano tão especial")], 1060),
  ("vid:drive_B2FD56C8.mp4@1.6", 4.2, (.50, .50, 1.0), (.50, .54, .90), [("kick", "NA NOSSA LOJA"), ("script", "Cada vestido"), ("sub", "levou um pedacinho da nossa história")], 1200),
  ("manequins_azul", 3.8, (.30, .48, 1.0), (.70, .48, 1.0), [("kick", "CASAMENTOS E MADRINHAS"), ("script", "Com carinho"), ("sub", "vestimos cada momento")], 1200),
  ("madrinha_azul_dourado", 3.8, (.50, .45, .95), (.50, .38, .78), [("kick", "FORMATURAS E FESTAS"), ("script", "Sonhos"), ("sub", "que viraram realidade")], 1200),
  ("terno_preto_sorriso", 3.8, (.50, .50, .90), (.50, .45, .75), [("kick", "NOIVOS E PADRINHOS"), ("title", "Ternos impecáveis"), ("sub", "em cada cerimônia")], 1200),
  ("menta_cetim", 4.4, (.50, .50, .95), (.50, .42, .78), [("kick", "A CADA CLIENTE"), ("script", "Obrigado"), ("sub", "pela confiança em cada fechamento")], 1200),
  ("manequins_verde", 4.2, (.70, .42, .80), (.35, .42, .80), [("kick", "25 DE DEZEMBRO"), ("script", "Feliz Natal"), ("sub", "cheio de luz, amor e família")], 1200),
  ("loja_cores", 4.6, (.50, .48, .80), (.50, .46, 1.0), [("kick", "QUE VENHA 2027"), ("script", "Novas festas"), ("sub", "e a gente aqui para te vestir")], 1200),
 ],
 "natal_loja": [  # clipes da pasta "Lotus" do Drive (gravação na loja: prova de vestidos e ateliê)
  ("vid:lotus_C466_9.mp4", 4.4, (.50, .50, 1.0), (.50, .48, .92), [("kick", "FLOR DE LÓTUS · 2026"), ("script_big", "Gratidão"), ("sub", "por um ano tão especial")], 1060),
  ("vid:lotus_C466_149.mp4", 4.2, (.50, .50, 1.0), (.50, .50, .92), [("kick", "NA NOSSA LOJA"), ("script", "Cada vestido"), ("sub", "levou um pedacinho da nossa história")], 1200),
  ("img_8612", 3.8, (.50, .50, 1.0), (.50, .45, .82), [("kick", "NOSSA VITRINE"), ("script", "Clima de Natal"), ("sub", "decorada com muito carinho")], 1200),
  ("vid:drive_B2FD56C8.mp4@1.6", 4.2, (.50, .50, 1.0), (.50, .46, .90), [("kick", "DETALHES DE NATAL"), ("script", "Cada cantinho"), ("sub", "enfeitado em cima das araras")], 1200),
  ("vid:lotus_C480_0.mp4", 3.8, (.50, .50, 1.0), (.50, .50, .92), [("kick", "NO NOSSO ATELIÊ"), ("script", "Cada ajuste"), ("sub", "feito com todo o cuidado")], 1200),
  ("vid:lotus_C476_0.mp4", 4.4, (.50, .50, 1.0), (.50, .44, .90), [("kick", "A CADA CLIENTE"), ("script", "Obrigado"), ("sub", "pela confiança em cada fechamento")], 1200),
  ("img_8612", 4.2, (.58, .30, .55), (.58, .26, .40), [("kick", "25 DE DEZEMBRO"), ("script", "Feliz Natal"), ("sub", "cheio de luz, amor e família")], 1200),
  ("vid:lotus_C474_0.mp4", 4.6, (.50, .50, 1.0), (.50, .50, .94), [("kick", "QUE VENHA 2027"), ("script", "Novas festas"), ("sub", "e a gente aqui para te vestir")], 1200),
 ],
 "natal_vozes": [  # casado com assets/flor_de_lotus/vozes/natal_rua_2.m4a (0-22,4 s); depois, espaço para o áudio da Bruna
  ("vid:lotus_C466_9.mp4", 4.5, (.50, .50, 1.0), (.50, .48, .92), [("kick", "FLOR DE LÓTUS · 2026"), ("script_big", "Gratidão"), ("sub", "por um ano tão especial")], 1060),
  ("vid:lotus_C466_149.mp4", 4.3, (.50, .50, 1.0), (.50, .50, .92), [("kick", "NOIVAS, MADRINHAS E CONVIDADAS"), ("script", "Cada vestido"), ("sub", "levou um pedacinho da nossa história")], 1200),
  ("terno_preto_sorriso", 4.8, (.50, .50, .90), (.50, .45, .75), [("kick", "NOIVOS E PADRINHOS"), ("title", "Ternos impecáveis"), ("sub", "em cada cerimônia")], 1200),
  ("img_8612", 2.6, (.50, .50, 1.0), (.50, .46, .86), [("kick", "NOSSA VITRINE"), ("script", "Clima de Natal"), ("sub", "cheio de luz")], 1200),
  ("vid:drive_B2FD56C8.mp4@1.6", 2.4, (.50, .50, 1.0), (.50, .47, .92), [("kick", "DETALHES DE NATAL"), ("script", "Amor e família"), ("sub", "em cada cantinho da loja")], 1200),
  ("img_8612", 3.8, (.58, .30, .55), (.58, .26, .40), [("kick", "25 DE DEZEMBRO"), ("script", "Feliz Natal"), ("sub", "com muito carinho, Flor de Lótus")], 1200),
  # ---- áudio da Bruna (tempos provisórios até chegar a gravação) ----
  ("vid:lotus_C480_0.mp4", 3.8, (.50, .50, 1.0), (.50, .50, .92), [("kick", "NO NOSSO ATELIÊ"), ("script", "Cada ajuste"), ("sub", "feito com todo o cuidado")], 1200),
  ("vid:lotus_C476_0.mp4", 4.4, (.50, .50, 1.0), (.50, .44, .90), [("kick", "A CADA CLIENTE"), ("script", "Obrigado"), ("sub", "pela confiança em cada fechamento")], 1200),
  ("vid:lotus_C474_0.mp4", 4.6, (.50, .50, 1.0), (.50, .50, .94), [("kick", "QUE VENHA 2027"), ("script", "Novas festas"), ("sub", "e a gente aqui para te vestir")], 1200),
 ],
 "natal_dueto": [  # falas alternadas (você e Bruna); durações vêm de natal_dueto.py -> assets/flor_de_lotus/vozes/natal_dueto_tempos.json
  ("vid:lotus_C466_9.mp4", 4.0, (.50, .50, 1.0), (.50, .48, .92), [("kick", "FLOR DE LÓTUS · 2026"), ("script_big", "Gratidão"), ("sub", "por um ano tão especial")], 1060),
  ("vid:bruna_1.mp4", 4.0, (.50, .50, 1.0), (.50, .46, .94), [("kick", "NA NOSSA LOJA"), ("script", "Cada vestido"), ("sub", "levou um pedacinho da nossa história")], 1200),
  ("vid:lotus_C466_149.mp4", 4.0, (.50, .50, 1.0), (.50, .50, .92), [], 1200),
  ("vid:lotus_C490_0.mp4", 4.0, (.50, .50, 1.0), (.50, .50, .92), [("kick", "VESTIMOS"), ("title", "Noivas e madrinhas"), ("sub", "e convidadas")], 1200),
  ("vid:lotus_C478_0.mp4", 4.0, (.50, .50, 1.0), (.50, .44, .88), [("kick", "FORMANDAS"), ("script", "Sonhos"), ("sub", "que viraram realidade")], 1200),
  ("terno_preto_sorriso", 4.0, (.50, .50, .90), (.50, .45, .75), [("kick", "NOIVOS E PADRINHOS"), ("title", "Ternos impecáveis"), ("sub", "em cada cerimônia")], 1200),
  ("vid:bruna_2.mp4", 4.0, (.50, .50, 1.0), (.50, .44, .90), [("kick", "POR ISSO"), ("script", "Obrigada"), ("sub", "pela confiança de vocês")], 1200),
  ("vid:lotus_C480_0.mp4", 4.0, (.50, .50, 1.0), (.50, .50, .92), [("kick", "NO NOSSO ATELIÊ"), ("script", "Cada prova"), ("sub", "e cada fechamento")], 1200),
  ("img_8612", 4.0, (.50, .50, 1.0), (.50, .46, .86), [("kick", "NOSSA VITRINE"), ("script", "Clima de Natal"), ("sub", "cheio de luz")], 1200),
  ("vid:drive_B2FD56C8.mp4@1.6", 4.0, (.50, .50, 1.0), (.50, .47, .92), [("kick", "DETALHES DE NATAL"), ("script", "Amor e família"), ("sub", "em cada cantinho da loja")], 1200),
  ("vid:bruna_3.mp4", 4.0, (.50, .50, 1.0), (.50, .46, .94), [("kick", "QUE VENHA 2027"), ("script", "Muitas festas")], 1200),
  ("vid:lotus_C474_0.mp4", 4.0, (.50, .50, 1.0), (.50, .50, .94), [("sub", "e a gente aqui pra te vestir")], 1340),
  ("img_8612", 4.0, (.58, .30, .55), (.58, .26, .40), [("kick", "25 DE DEZEMBRO"), ("script", "Feliz Natal"), ("sub", "com carinho, Flor de Lótus")], 1200),
 ],
 "ano_novo": [  # Reel de Ano Novo: Karyna (fora do git) intercalada com vídeos da loja e fotos de modelos
  ("vid:karyna_1.mp4", 2.15, (.50, .50, 1.0), (.50, .46, .92), [("kick", "FLOR DE LÓTUS"), ("script_big", "Obrigada"), ("sub", "por 2026")], 1060),
  ("madrinha_azul_dourado", 1.5, (.50, .50, 1.0), (.50, .42, .86), [], 1200),
  ("vid:lotus_C466_9.mp4", 1.9, (.50, .50, 1.0), (.50, .48, .92), [("kick", "EM 2026"), ("script", "Cada prova")], 1200),
  ("lavanda_091", 1.5, (.47, .50, 1.0), (.47, .42, .86), [], 1200),
  ("vid:karyna_2.mp4", 1.6, (.50, .50, 1.0), (.50, .47, .94), [], 1200),
  ("terno_preto_sorriso", 1.5, (.50, .50, .95), (.50, .42, .80), [], 1200),
  ("vid:lotus_C476_0.mp4", 1.9, (.50, .50, 1.0), (.50, .44, .90), [("kick", "EM 2026"), ("script", "Cada sorriso")], 1200),
  ("rosa_076", 1.5, (.52, .50, 1.0), (.52, .42, .86), [], 1200),
  ("vid:karyna_3.mp4", 1.6, (.50, .50, 1.0), (.50, .47, .94), [], 1200),
  ("menta_cetim", 1.5, (.50, .50, 1.0), (.50, .42, .86), [], 1200),
  ("vid:lotus_C478_0.mp4", 1.9, (.50, .50, 1.0), (.50, .44, .88), [("kick", "EM 2026"), ("script", "Cada festa")], 1200),
  ("roxo_128", 1.5, (.50, .50, 1.0), (.50, .42, .86), [], 1200),
  ("vid:karyna_4.mp4", 2.4, (.50, .50, 1.0), (.50, .46, .92), [("kick", "NOVO ANO, NOVAS FESTAS"), ("script", "Te esperamos"), ("title", "em 2027")], 1200),
 ],
 "mae_noivos": [
  ("verde_bordado", 3.6, (.52, .50, 1.0), (.52, .42, .80), [("kick", "PALETAS DE CASAMENTO"), ("title", "A mãe dos noivos"), ("title_acc", "não é madrinha"), ("sub", "veja como acertar")], 1120),
  ("loja_cores", 3.2, (.35, .45, 1.0), (.62, .45, .90), [("kick", "NO CASAMENTO"), ("script", "Cada vestido"), ("sub", "tem o seu lugar"), ("sub", "e a noiva é sempre o 1º destaque")], 1150),
  ("rose_075", 3.0, (.47, .40, .62), (.47, .34, .48), [("kick", "2º · MÃE DOS NOIVOS"), ("title", "Mais trabalhado"), ("sub", "bordado, pedraria e renda")], 1230),
  ("manequins_azul", 3.0, (.30, .50, 1.0), (.70, .50, 1.0), [("kick", "3º · MADRINHAS"), ("title", "Brilho e manga"), ("sub", "na paleta da noiva")], 1230),
  ("rosa_076", 2.8, (.52, .50, 1.0), (.52, .44, .85), [("kick", "4º · CONVIDADAS"), ("title", "Mais básico"), ("sub", "modelos simples e leves")], 1230),
  ("manequins_verde", 2.5, (.40, .45, .70), (.60, .45, .70), [("kick", "COMBINAÇÃO 01 · MADRINHAS"), ("title_acc", "verde-oliva"), ("sub", "com brilho")], 1270),
  ("verde_bordado", 2.8, (.52, .55, 1.0), (.52, .45, .78), [("kick", "MÃE DOS NOIVOS"), ("title_acc", "esmeralda"), ("sub", "toda bordada")], 1270),
  ("manequins_azul", 2.5, (.20, .50, .85), (.45, .50, .85), [("kick", "COMBINAÇÃO 02 · MADRINHAS"), ("title_acc", "azul-marinho"), ("sub", "com brilho e manga")], 1270),
  ("azul_royal_016", 2.8, (.47, .50, 1.0), (.47, .42, .80), [("kick", "MÃE DOS NOIVOS"), ("title_acc", "azul royal"), ("sub", "com pedraria e renda")], 1270),
  ("manequins_fucsia", 2.5, (.30, .50, .95), (.70, .50, .95), [("kick", "COMBINAÇÃO 03 · MADRINHAS"), ("title_acc", "fúcsia"), ("sub", "com brilho e manga")], 1270),
  ("rose_075", 2.8, (.47, .50, 1.0), (.47, .42, .82), [("kick", "MÃE DOS NOIVOS"), ("title_acc", "rosé bordado"), ("sub", "delicado e trabalhado")], 1270),
  ("menta_cetim", 2.5, (.50, .50, 1.0), (.50, .44, .85), [("kick", "COMBINAÇÃO 04 · MADRINHAS"), ("title_acc", "verde-menta"), ("sub", "leve e claro")], 1270),
  ("azul_marinho_011", 2.8, (.43, .50, 1.0), (.43, .42, .82), [("kick", "MÃE DOS NOIVOS"), ("title_acc", "azul-marinho"), ("sub", "toda em renda")], 1270),
  ("terracota_041", 2.5, (.50, .50, 1.0), (.50, .44, .85), [("kick", "COMBINAÇÃO 05 · MADRINHAS"), ("title_acc", "terracota"), ("sub", "com brilho e manga")], 1270),
  ("cobre_105", 2.8, (.47, .50, 1.0), (.47, .40, .80), [("kick", "MÃE DOS NOIVOS"), ("title_acc", "cobre"), ("sub", "toda em pedraria")], 1270),
  ("lavanda_091", 2.5, (.47, .50, 1.0), (.47, .44, .85), [("kick", "COMBINAÇÃO 06 · MADRINHAS"), ("title_acc", "lilás"), ("sub", "com manga em tule")], 1270),
  ("roxo_128", 2.8, (.50, .50, 1.0), (.50, .42, .80), [("kick", "MÃE DOS NOIVOS"), ("title_acc", "uva"), ("sub", "toda trabalhada")], 1270),
  ("loja_cores", 3.4, (.62, .45, .90), (.40, .45, 1.0), [("kick", "O QUE EVITAR"), ("title", "Branco é da noiva"), ("sub", "mãe nunca básica demais"), ("sub", "madrinha nunca acima da mãe")], 1150),
  ("manequins_fucsia", 3.0, (.50, .45, .80), (.50, .45, .95), [("kick", "DICA"), ("script", "Traga a paleta"), ("sub", "e a gente monta junto")], 1180),
 ],
}
SHOTS = SPECS[NOME]
if NOME == "natal_dueto":  # durações casadas com as falas
    import json
    _d = json.load(open(os.path.join(A, "flor_de_lotus", "vozes", "natal_dueto_tempos.json")))["cenas"]
    SHOTS = [(s[0], d) + s[2:] for s, d in zip(SHOTS, _d)]
if MASC: fl_outro.usar_tema_masculino()
if NATAL: fl_outro.TXT.update(tag="Feliz Natal e um lindo 2027", cta="Gratidão por estar com a gente")
if NOME == "ano_novo": fl_outro.TXT.update(tag="Feliz Ano Novo!", cta="Te esperamos em 2027")
if NOME == "mae_noivos": fl_outro.TXT.update(tag="Vestidos para mães e madrinhas", cta="Traga a paleta da noiva")
if NOME == "loja_completa": fl_outro.TXT.update(tag="Vestidos de festa e ternos", cta="Venha conhecer a loja")

_cache = {}
VD = os.path.join(A, "flor_de_lotus", "videos")
def video_frames(name):
    """decodifica o vídeo inteiro (curto) em quadros 1080x1920"""
    if name not in _cache:
        vids = [k for k in _cache if k.endswith(".mp4")]
        for k in vids[:-1]: del _cache[k]  # mantém só o vídeo anterior (transição) na memória
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(VD, name), "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
        n = len(raw) // (W * H * 3)
        _cache[name] = [Image.frombuffer("RGB", (W, H), raw[i * W * H * 3:(i + 1) * W * H * 3], "raw", "RGB", 0, 1) for i in range(n)]
    return _cache[name]
def photo(name, lt=0.0):
    if name.startswith("vid:"):  # "vid:arquivo.mp4@1.5" começa o vídeo 1,5 s adiantado
        nm, _, off = name[4:].partition("@")
        fr = video_frames(nm); return fr[min(len(fr) - 1, int((lt + float(off or 0)) * FPS))]
    if name not in _cache:
        fl = os.path.join(A, "flor_de_lotus")  # hd/ (fotos melhoradas) > drive/ > catalogo/
        p = next(q for q in (os.path.join(fl, "hd", name + ".jpg"), os.path.join(PH, name + ".jpg"), os.path.join(fl, "catalogo", name + ".jpg")) if os.path.exists(q))
        im = Image.open(p).convert("RGB")
        im = ImageEnhance.Color(im).enhance(1.05); _cache[name] = ImageEnhance.Contrast(im).enhance(1.04)
    return _cache[name]
GRAD = Image.new("RGBA", (W, H), (0, 0, 0, 0)); _g = ImageDraw.Draw(GRAD)
for y in range(H):
    k = max(0.0, min(1.0, (y - 950) / 600)); top = max(0.0, 1 - y / 260)
    _g.line((0, y, W, y), fill=(8, 8, 10, int(185 * k ** 1.2 + 90 * top ** 1.6)))
LAYERS = [layer(s[4], s[5])[0] for s in SHOTS]

def shot_frame(i, lt):
    name, dur, a, b, _, _ = SHOTS[i]; im = photo(name, lt); pw, ph = im.size
    u = lt / (dur + XF); u = u * u * (3 - 2 * u)  # suave
    cx, cy, h = [a[j] + (b[j] - a[j]) * u for j in range(3)]
    ch = h * ph; cw = ch * W / H
    if cw > pw: cw = pw; ch = cw * H / W
    x0 = min(max(cx * pw - cw / 2, 0), pw - cw); y0 = min(max(cy * ph - ch / 2, 0), ph - ch)
    fr = im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch)).convert("RGBA")
    fr.alpha_composite(GRAD)
    al = min(ease((lt - 0.25) / 0.6), 1 - ease((lt - (dur - 0.35)) / 0.35))
    if al > 0:
        Lr = LAYERS[i]; dy = int(28 * (1 - al))
        La = Lr.copy(); La.putalpha(Lr.getchannel("A").point(lambda v: int(v * al)))
        fr.alpha_composite(La, (0, dy) if dy else (0, 0))
    return fr.convert("RGB")

# linha do tempo com sobreposição XF entre cenas
starts, t = [], 0.0
for s in SHOTS: starts.append(t); t += s[1]
OUT_START = t; TOTAL = t + fl_outro.OUTRO
def frame(T):
    for i in range(len(SHOTS)):
        s0 = starts[i]; e0 = s0 + SHOTS[i][1]
        if s0 <= T < e0:
            return shot_frame(i, T - s0)
    return fl_outro.outro_frame(T - OUT_START)
def frame_x(T):
    """com transição: os últimos XF s de cada cena se fundem com o início da próxima"""
    base = frame(T)
    for i in range(len(SHOTS)):
        e0 = starts[i] + SHOTS[i][1]
        if e0 <= T < e0 + XF:
            prev = shot_frame(i, T - starts[i])
            return Image.blend(prev, base, (T - e0) / XF)
    return base

import math, random
_rng = random.Random(7)
SPARK = [(_rng.random(), _rng.random(), _rng.uniform(2, 6), _rng.uniform(0.2, 0.6), _rng.random() * 6.28, _rng.uniform(0.6, 1.6)) for _ in range(70)]
def natal_fx(img, T):
    if not NATAL: return img
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for x0, y0, r, sp, ph, tw in SPARK:
        x = (x0 * W + 25 * math.sin(T * 0.6 + ph)) % W; y = (y0 * H + T * sp * 90) % H
        a = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(T * 2.2 * tw + ph))
        d.ellipse((x - r * 2.2, y - r * 2.2, x + r * 2.2, y + r * 2.2), fill=(255, 220, 160, int(40 * a)))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 238, 200, int(200 * a)))
        if r > 4.8:  # estrelinhas
            d.line((x - r * 3, y, x + r * 3, y), fill=(255, 240, 210, int(170 * a)), width=2)
            d.line((x, y - r * 3, x, y + r * 3), fill=(255, 240, 210, int(170 * a)), width=2)
    out = img.convert("RGBA"); out.alpha_composite(L.filter(ImageFilter.GaussianBlur(0.8))); return out.convert("RGB")

if "--preview" in sys.argv:
    pd = sys.argv[sys.argv.index("--preview") + 1]; os.makedirs(pd, exist_ok=True)
    th = [natal_fx(shot_frame(i, SHOTS[i][1] * 0.6), starts[i] + 2).resize((216, 384)) for i in range(len(SHOTS))] + [fl_outro.outro_frame(5.5).convert("RGB").resize((216, 384))]
    sh = Image.new("RGB", (216 * min(7, len(th)), 384 * ((len(th) + 6) // 7)))
    for k, x in enumerate(th): sh.paste(x, (216 * (k % 7), 384 * (k // 7)))
    sh.save(os.path.join(pd, f"{NOME}.jpg")); sys.exit()

p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-maxrate", "12M", "-bufsize", "24M", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for n in range(int(TOTAL * FPS)): p.stdin.write(natal_fx(frame_x(n / FPS), n / FPS).tobytes())
p.stdin.close(); p.wait(); print(f"{TOTAL:.2f}")
