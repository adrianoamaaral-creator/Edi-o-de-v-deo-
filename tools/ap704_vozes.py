"""Vozes de IA (Kokoro, sem chave) da série Apartamento 704.
Uso: ap704_vozes.py kokoro.onnx voices.bin saida.wav"""
import sys, subprocess, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro(sys.argv[1], sys.argv[2]); SR = 24000
def mix(*p): return sum(k.get_voice_style(n) * w for n, w in p)
# estilo, velocidade, tom (1 = original), filtro
VOZ = {
 "narrador": (mix(("pm_alex", .6), ("am_onyx", .4)), .92, .94, None),
 "porteiro": (mix(("pm_santa", 1.)), 1.0, 1.0, "highpass=f=350,lowpass=f=3000,volume=1.4"),
 "marina":   (mix(("pf_dora", .6), ("af_heart", .4)), .95, 1.06, None),
 "mae":      (mix(("pf_dora", .6), ("bf_emma", .4)), .82, .88, None),
 "porta":    (mix(("pf_dora", .6), ("bf_emma", .4)), .82, .88, "lowpass=f=1100,aecho=0.8:0.6:45:0.3,volume=1.8"),
}
def fala(quem, texto):
    st, vel, tom, filt = VOZ[quem]
    a, _ = k.create(texto, voice=st, speed=vel / tom, lang="pt-br")
    f = f"asetrate={int(SR*tom)},aresample={SR}" + ("," + filt if filt else "")
    r = subprocess.run(["ffmpeg","-v","error","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-af",f,"-f","f32le","-"],
                       input=a.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32)
CAP1 = [("narrador","O porteiro avisou que a mãe dela estava subindo. Mas a mãe dela estava sentada no sofá.",.6),
 ("narrador","Duas e treze da manhã. Sétimo andar.",.4),
 ("narrador","Marina atendeu no terceiro toque.",.35),
 ("porteiro","Dona Marina? Sua mãe esqueceu a chave. Já está subindo.",.5),
 ("narrador","Marina olhou para o sofá. A mãe dela estava ali. Acordada.",.5),
 ("narrador","Ela abriu a câmera do elevador.",.35),
 ("narrador","O mesmo roupão. O mesmo cabelo. De costas.",.4),
 ("narrador","Quinto. Sexto. Sétimo.",.4),
 ("narrador","Antes de sair, ela olhou para a câmera. E sorriu.",.5),
 ("narrador","A campainha tocou.",.6),
 ("porta","Filha? Abre. Está frio aqui fora.",.5),
 ("narrador","Era a voz dela. Igualzinha.",.5),
 ("mae","Não abre. Ela já veio ontem.",.6),
 ("marina","E o que aconteceu ontem?",.8),
 ("mae","Ontem... você abriu.",.8)]
if __name__ == "__main__":
    out, t = [], 0
    for q, tx, p in CAP1:
        a = fala(q, tx); a = a / (np.abs(a).max() + 1e-6) * .8
        print(f"{t:6.2f} {t+len(a)/SR:6.2f} {q:9s} {tx}"); out += [a, np.zeros(int(p*SR), np.float32)]; t += len(a)/SR + p
    sf.write(sys.argv[3], np.concatenate(out), SR)
