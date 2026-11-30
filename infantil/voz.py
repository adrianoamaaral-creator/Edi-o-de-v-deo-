"""Gera a narração do episódio (Piper TTS, offline) e a linha do tempo que sincroniza a animação.
Uso: voz.py episodio.json MODELO.onnx PASTA_SAIDA
Saída: PASTA_SAIDA/voz.wav (mono 22050 Hz), PASTA_SAIDA/linha_tempo.json, PASTA_SAIDA/legendas.srt
Vozes: "narrador" = voz do modelo Piper; "lulu", "bebe"… = mesma voz com tom mais agudo; "bia" e "vovo" = voz feminina (Kokoro).
A boca animada segue as falas de qualquer voz que não seja o narrador."""
import sys, json, os, subprocess, wave, tempfile
import numpy as np

EP, MODEL, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
ep = json.load(open(EP, encoding="utf-8"))
SR = 22050
VOZES = {  # length_scale (>1 = mais devagar), tom (multiplicador de frequência)
    "narrador": dict(len=1.05, tom=1.0),
    "lulu": dict(len=1.12, tom=1.24),
    "bebe": dict(len=1.08, tom=1.36),
    "papai": dict(len=1.0, tom=0.97),
    "pipoca": dict(len=1.05, tom=1.3),
    "feijao": dict(len=0.98, tom=1.5),
    # vozes femininas (Kokoro TTS, offline): precisam de KOKORO_DIR com model.onnx e voices.npz
    "bia": dict(motor="kokoro", kvoz="pf_dora", vel=0.9, tom=1.22),
    "vovo": dict(motor="kokoro", kvoz="pf_dora", vel=0.84, tom=0.93),
}
# o episódio pode trocar/definir vozes no campo "vozes", ex.:
# "vozes": {"bia": {"motor": "eleven", "voice_id": "...", "modelo": "eleven_v3", "tom": 1.2}}
VOZES.update(ep.get("vozes", {}))

def eleven(texto, v, out_path):
    """ElevenLabs TTS. A chave vem de ELEVEN_API_KEY ou do arquivo em ELEVEN_KEY_FILE (nunca do repositório)."""
    import urllib.request
    key = os.environ.get("ELEVEN_API_KEY") or open(os.environ["ELEVEN_KEY_FILE"]).read().strip()
    body = {"text": texto, "model_id": v.get("modelo", "eleven_multilingual_v2"),
            "voice_settings": {"stability": v.get("estabilidade", 0.45), "similarity_boost": 0.8, "style": v.get("estilo", 0.45), "use_speaker_boost": True}}
    if v.get("modelo") == "eleven_v3": body["voice_settings"] = {"stability": v.get("estabilidade", 0.5)}
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{v['voice_id']}?output_format=mp3_44100_128",
                                 data=json.dumps(body).encode(), headers={"xi-api-key": key, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r: open(out_path, "wb").write(r.read())

_kok = []
def kokoro():
    if not _kok:
        from kokoro_onnx import Kokoro
        d = os.environ.get("KOKORO_DIR", "kokoro"); _kok.append(Kokoro(f"{d}/model.onnx", f"{d}/voices.npz"))
    return _kok[0]
PAUSA_FALA, PAUSA_CENA, PAUSA_CONTA, INICIO = 0.35, 0.7, 0.5, 0.6
cache = {}

def sintetiza(texto, voz, ls=None):
    key = (texto, voz, ls)
    if key in cache: return cache[key]
    v = dict(VOZES[voz])
    if ls and "len" in v: v["len"] = ls
    with tempfile.TemporaryDirectory() as d:
        raw, fx = f"{d}/a.wav", f"{d}/b.wav"
        sr_in = SR
        if v.get("motor") == "eleven":
            eleven(texto, v, f"{d}/e.mp3"); sr_in = 44100
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{d}/e.mp3", "-ar", "44100", "-ac", "1", raw], check=True)
        elif v.get("motor") == "kokoro":
            a, sr = kokoro().create(texto, voice=v["kvoz"], speed=v["vel"] / (ls or 1.0), lang="pt-br")
            sr_in = sr; w = wave.open(raw, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
        else:
            subprocess.run(["piper", "-m", MODEL, "-f", raw, "--length-scale", str(v["len"]), "--sentence-silence", "0.15"],
                           input=texto.encode(), check=True, capture_output=True)
        t = v["tom"]
        af = f"asetrate={sr_in * t:.0f},aresample={SR},atempo={1 / t:.4f}," if t != 1 else ""
        af += "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
        af += "highpass=f=80,loudnorm=I=-16:TP=-1.5"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ar", str(SR), "-ac", "1", fx], check=True)
        w = wave.open(fx); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    cache[key] = a; return a

pista = []; cursor = [INICIO]; legendas = []
def poe(texto, voz, ls=None):
    a = sintetiza(texto, voz, ls); t0 = cursor[0]
    pista.append((t0, a, voz)); t1 = t0 + len(a) / SR; cursor[0] = t1
    legendas.append((t0, t1, texto))
    return dict(voz=voz, texto=texto, ini=round(t0, 3), fim=round(t1, 3))
def pausa(s): cursor[0] += s

cenas = []
for c in ep["cenas"]:
    ini = cursor[0]; cena = {k: v for k, v in c.items() if k not in ("falas", "antes", "depois", "contagem")}
    for parte in ("falas", "antes"):
        if parte in c:
            cena[parte] = []
            for f in c[parte]:
                d = poe(f["texto"], f["voz"], f.get("len")); d.update({k: v for k, v in f.items() if k not in ("texto", "voz", "len")})
                cena[parte].append(d); pausa(f.get("pausa", PAUSA_FALA))
    if "contagem" in c:
        pausa(0.25); cena["contagem"] = []
        for w in c["contagem"]: cena["contagem"].append(poe(w, ep.get("voz_contagem", "lulu"))); pausa(PAUSA_CONTA)
    if "depois" in c:
        cena["depois"] = []
        for f in c["depois"]: cena["depois"].append(poe(f["texto"], f["voz"])); pausa(PAUSA_FALA)
    pausa(PAUSA_CENA if c["tipo"] != "final" else 2.2)
    cena["ini"], cena["fim"] = round(ini, 3), round(cursor[0], 3); cenas.append(cena)

dur = cursor[0]; n = int(dur * SR) + 1
mix = np.zeros(n, np.float32); por_voz = {}
for t0, a, voz in pista:
    s = int(t0 * SR); mix[s:s + len(a)] += a
    por_voz.setdefault(voz, np.zeros(n, np.float32))[s:s + len(a)] += a
mix = np.clip(mix, -1, 1)
w = wave.open(f"{OUT}/voz.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()

# abertura da boca por quadro (30 fps), a partir do volume de cada voz
FPS = 30; hop = SR // FPS; nf = int(dur * FPS) + 1
def boca_de(x):
    rms = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) if i * hop < n else 0 for i in range(nf)])
    return [round(float(b), 3) for b in np.clip((rms - 0.015) / 0.12, 0, 1)]
bocas = {v: boca_de(x) for v, x in por_voz.items()}
personagens = sum((x for v, x in por_voz.items() if v != "narrador"), np.zeros(n, np.float32))
json.dump(dict(dur=round(dur, 3), fps=FPS, cenas=cenas, boca=boca_de(personagens), bocas=bocas,
               titulo=ep["titulo"], subtitulo=ep.get("subtitulo", ""), trilha=ep.get("trilha", {})),
          open(f"{OUT}/linha_tempo.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

def ts(s): h, r = divmod(s, 3600); m, r = divmod(r, 60); return f"{int(h):02d}:{int(m):02d}:{int(r):02d},{int(r % 1 * 1000):03d}"
with open(f"{OUT}/legendas.srt", "w", encoding="utf-8") as f:
    for i, (a, b, t) in enumerate(legendas, 1): f.write(f"{i}\n{ts(a)} --> {ts(b)}\n{t}\n\n")
print(f"ok: {dur:.1f} s, {len(legendas)} falas")
