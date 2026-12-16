"""Estima a homografia quadro-a-quadro de um vídeo filmado de uma tela (câmera na mão).
Uso: python3 track_screen.py video.mp4 saida.npy
Salva array (N,3,3): H[i] leva coordenadas do quadro i para o quadro i+1 (resolução cheia).
"""
import sys, cv2, numpy as np

src, out = sys.argv[1], sys.argv[2]
cap = cv2.VideoCapture(src)
SC = 0.5
prev = None
Hs = []
S = np.diag([SC, SC, 1.0]); Si = np.linalg.inv(S)
while True:
    ok, fr = cap.read()
    if not ok:
        break
    g = cv2.cvtColor(cv2.resize(fr, None, fx=SC, fy=SC, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    if prev is not None:
        H = np.eye(3)
        p0 = cv2.goodFeaturesToTrack(prev, 600, 0.01, 7)
        if p0 is not None and len(p0) >= 12:
            p1, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, p0, None, winSize=(21, 21), maxLevel=4)
            m = st.ravel() == 1
            if m.sum() >= 12:
                Hh, inl = cv2.findHomography(p0[m], p1[m], cv2.RANSAC, 2.0)
                if Hh is not None:
                    H = Si @ Hh @ S
        Hs.append(H)
    prev = g
Hs.append(np.eye(3))
np.save(out, np.array(Hs))
print(len(Hs), "quadros")
