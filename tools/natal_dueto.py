"""Reel de Natal com falas alternadas (você e Bruna).
Monta a trilha de voz, calcula a duração de cada cena (natal_dueto_tempos.json) e, com --mix VIDEO SAIDA, mistura voz + música.
Enquanto o áudio da Bruna não chega, as falas dela entram como silêncio com duração estimada.
Quando chegar: salve em assets/flor_de_lotus/vozes/bruna_natal.m4a e preencha BRUNA_CORTES (início, fim de cada fala, em s)."""
import sys, os, json, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); VZ = os.path.join(HERE, "..", "assets", "flor_de_lotus", "vozes")
SR = 48000
VOCE = os.path.join(VZ, "natal_rua_2.m4a"); BRUNA = os.path.join(VZ, "bruna_natal.m4a")
BRUNA_CORTES = [(0.58, 5.25), (5.92, 10.80), (11.35, 18.55), (19.30, 25.12), (25.79, 26.78), (26.84, 28.18)]  # 5ª = "Feliz Natal", 6ª = "com muito carinho"
BRUNA_EST = [3.6, 3.2, 4.6, 3.8, 2.6]  # estimativa (s) de cada fala dela
# (quem, índice da fala, cenas que cobre com a fração do tempo)
FALAS = [
 ("voce", (0.95, 4.10), [1.0]),          # 2026 foi um ano muito especial para a Flor de Lótus
 ("bruna", 0, [0.55, 0.45]),             # Cada vestido que saiu daqui levou um pedacinho da nossa história
 ("voce", (4.66, 7.95), [1.0]),          # Vestimos noivas, madrinhas, convidadas…
 ("bruna", 1, [1.0]),                    # …formandas, e tantos sonhos que viraram realidade
 ("voce", (9.00, 13.05), [1.0]),         # E também noivos e padrinhos impecáveis em cada cerimônia
 ("bruna", 2, [0.35, 0.65]),             # Por isso, obrigada! Por cada prova, cada fechamento e pela confiança
 ("voce", (13.90, 17.85), [0.5, 0.5]),   # Que o seu Natal seja cheio de luz, de amor e de família
 ("bruna", 3, [0.45, 0.55]),             # E que 2027 venha com muitas festas… e a gente aqui pra te vestir
 ("juntos", ((18.95, 19.95), 4, 5, (21.05, 21.98)), [1.0]),  # "Feliz Natal!" juntos; Bruna: "com muito carinho"; você: "Flor de Lótus"
]
LEAD, GAP, TAIL = 0.35, 0.30, 0.9

def load(p):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
def nivel(x, alvo=-20.0):
    """iguala o volume das duas gravações (RMS só dos trechos com voz)"""
    n = int(0.05 * SR); fr = x[:len(x) // n * n].reshape(-1, n); r = np.sqrt((fr ** 2).mean(1)) + 1e-9
    v = r[20 * np.log10(r) > -45]; g = 10 ** ((alvo - 20 * np.log10(np.sqrt((v ** 2).mean()))) / 20); return (x * g).astype(np.float32)
def fade(x, f=0.04):
    n = min(int(f * SR), len(x) // 2); x = x.copy(); r = np.linspace(0, 1, n, dtype=np.float32); x[:n] *= r; x[-n:] *= r[::-1]; return x
voce = nivel(load(VOCE)); bruna = nivel(load(BRUNA)) if (BRUNA_CORTES and os.path.exists(BRUNA)) else None
def trecho(src, a, b): return fade(src[int(a * SR):int(b * SR)])
def fala_bruna(i):
    if bruna is not None: a, b = BRUNA_CORTES[i]; return trecho(bruna, a, b)
    return np.zeros(int(BRUNA_EST[i] * SR), np.float32)

trilha, cenas, falas_t, t = [np.zeros(int(LEAD * SR), np.float32)], [], [], LEAD
for k, (quem, ref, fr) in enumerate(FALAS):
    if quem == "voce": x = trecho(voce, *ref)
    elif quem == "bruna": x = fala_bruna(ref)
    else:
        a = trecho(voce, *ref[0]); b = fala_bruna(ref[1]); n = max(len(a), len(b))
        x = np.zeros(n, np.float32); x[:len(a)] += a * 0.75; x[:len(b)] += b * 0.75
        x = np.concatenate([x, np.zeros(int(0.12 * SR), np.float32), fala_bruna(ref[2]), np.zeros(int(0.15 * SR), np.float32), trecho(voce, *ref[3])])
    d = len(x) / SR; falas_t.append((quem, round(t, 2), round(t + d, 2)))
    trilha += [x, np.zeros(int(GAP * SR), np.float32)]
    bloco = d + GAP + (LEAD if k == 0 else 0) + (TAIL if k == len(FALAS) - 1 else 0)
    cenas += [round(bloco * f, 3) for f in fr]; t += d + GAP
v = np.concatenate(trilha)
json.dump({"cenas": cenas, "falas": falas_t, "bruna_real": bruna is not None}, open(os.path.join(VZ, "natal_dueto_tempos.json"), "w"), indent=1)
print("cenas:", cenas, "total falas:", round(len(v) / SR, 2))
for f in falas_t: print(f)

if "--mix" in sys.argv:
    V, OUT = sys.argv[sys.argv.index("--mix") + 1:][:2]
    wav = os.path.join(os.path.dirname(os.path.abspath(OUT)), ".voz_dueto.f32")
    v.tofile(wav)
    D = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", V], capture_output=True, text=True).stdout)
    vend = falas_t[-1][2]
    MUS = os.path.join(HERE, "..", "assets", "musicas", "Kevin_MacLeod_Jingle_Bells_Calm.mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", V, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", wav, "-i", MUS, "-filter_complex",
        f"[1:a]highpass=f=80,acompressor=threshold=-20dB:ratio=3,loudnorm=I=-16:TP=-1.5,aresample={SR}[v];"
        f"[2:a]atrim=0:{D},volume='if(lt(t,{vend}),1.1,2.4)':eval=frame,afade=t=in:d=0.8,afade=t=out:st={D - 2.5}:d=2.5,aresample={SR}[m];"
        f"[v][m]amix=inputs=2:normalize=0:duration=longest,atrim=0:{D}[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], check=True)
    os.remove(wav)
