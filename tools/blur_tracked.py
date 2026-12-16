"""Borra regiões de um vídeo filmado de uma tela, seguindo o movimento da câmera.

Uso:
  python3 blur_tracked.py video.mp4 H.npy regioes.json saida.mp4            # render completo (sem áudio)
  python3 blur_tracked.py video.mp4 H.npy regioes.json preview.jpg T0 T1 P  # folha de conferência

regioes.json: lista de {"t0":s, "t1":s, "at":s, "box":[x0,y0,x1,y1]} ou "poly":[[x,y],...]
  A região é desenhada no quadro do instante "at" e levada aos quadros entre t0 e t1
  pelas homografias quadro-a-quadro (H.npy, de track_screen.py).
"""
import sys, json, subprocess, cv2, numpy as np

src, hpath, rpath, out = sys.argv[1:5]
H = np.load(hpath)
regs = json.load(open(rpath))
cap = cv2.VideoCapture(src)
fps = cap.get(cv2.CAP_PROP_FPS)
N = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
W, Hh = int(cap.get(3)), int(cap.get(4))

def poly_of(r):
    if "poly" in r:
        return np.array(r["poly"], float)
    x0, y0, x1, y1 = r["box"]
    return np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], float)

# pré-calcula o polígono de cada região em cada quadro
per_frame = {}
for r in regs:
    a = int(round(r["at"] * fps)); f0 = max(0, int(r["t0"] * fps)); f1 = min(N - 1, int(np.ceil(r["t1"] * fps)))
    P = poly_of(r); pts = np.hstack([P, np.ones((len(P), 1))]).T
    M = np.eye(3)
    for i in range(a, f1 + 1):               # para frente
        if i > a: M = H[i - 1] @ M
        if i >= f0: per_frame.setdefault(i, []).append(M @ pts)
    M = np.eye(3)
    for i in range(a - 1, f0 - 1, -1):       # para trás
        M = np.linalg.inv(H[i]) @ M
        per_frame.setdefault(i, []).append(M @ pts)

def apply(fr, i):
    ps = per_frame.get(i)
    if not ps: return fr
    mask = np.zeros(fr.shape[:2], np.uint8)
    for p in ps:
        q = (p[:2] / p[2]).T
        cv2.fillPoly(mask, [np.round(q).astype(np.int32)], 255)
    mask = cv2.dilate(mask, np.ones((9, 9), np.uint8))
    small = cv2.resize(fr, (W // 16, Hh // 16), interpolation=cv2.INTER_AREA)
    pix = cv2.resize(small, (W, Hh), interpolation=cv2.INTER_NEAREST)
    pix = cv2.GaussianBlur(pix, (31, 31), 0)
    m = cv2.GaussianBlur(mask, (9, 9), 0).astype(np.float32)[..., None] / 255
    return (fr * (1 - m) + pix * m).astype(np.uint8)

if out.endswith(".jpg"):
    t0, t1, step = map(float, sys.argv[5:8])
    tiles = []
    t = t0
    while t <= t1 + 1e-6:
        i = int(round(t * fps)); cap.set(cv2.CAP_PROP_POS_FRAMES, i); ok, fr = cap.read()
        fr = apply(fr, i); cv2.putText(fr, f"{t:.1f}", (10, 50), 0, 1.5, (0, 0, 255), 4)
        tiles.append(cv2.resize(fr, (360, 640))); t += step
    while len(tiles) % 6: tiles.append(np.zeros_like(tiles[0]))
    rows = [cv2.hconcat(tiles[k:k + 6]) for k in range(0, len(tiles), 6)]
    cv2.imwrite(out, cv2.vconcat(rows), [cv2.IMWRITE_JPEG_QUALITY, 80])
else:
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{Hh}",
                          "-r", f"{fps}", "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "medium",
                          "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    i = 0
    while True:
        ok, fr = cap.read()
        if not ok: break
        p.stdin.write(apply(fr, i).tobytes()); i += 1
    p.stdin.close(); p.wait()
    print(i, "quadros")
