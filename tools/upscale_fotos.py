"""Melhora a nitidez de fotos com Real-ESRGAN x4 (ONNX, CPU), em blocos.
Uso: upscale_fotos.py MODELO.onnx SAIDA_DIR foto1.jpg [foto2.jpg ...]
Fotos pequenas (catálogo) sobem 4x; a saída é limitada a 2400 px no lado maior."""
import sys, os, numpy as np, onnxruntime as ort
from PIL import Image, ImageOps
model, outd, files = sys.argv[1], sys.argv[2], sys.argv[3:]
os.makedirs(outd, exist_ok=True)
so = ort.SessionOptions(); so.intra_op_num_threads = os.cpu_count()
sess = ort.InferenceSession(model, so, providers=["CPUExecutionProvider"])
T, PAD, SC = 128, 12, 4
def up(im):
    a = np.asarray(im, dtype=np.float32).transpose(2, 0, 1) / 255.0; c, h, w = a.shape
    out = np.zeros((3, h * SC, w * SC), np.float32)
    for y in range(0, h, T):
        for x in range(0, w, T):
            y0, x0 = max(0, y - PAD), max(0, x - PAD); y1, x1 = min(h, y + T + PAD), min(w, x + T + PAD)
            r = sess.run(None, {"input": a[None, :, y0:y1, x0:x1]})[0][0]
            ty, tx = min(T, h - y), min(T, w - x)
            out[:, y * SC:(y + ty) * SC, x * SC:(x + tx) * SC] = r[:, (y - y0) * SC:(y - y0 + ty) * SC, (x - x0) * SC:(x - x0 + tx) * SC]
    return Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8).transpose(1, 2, 0))
for f in files:
    im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
    if im.size == (384, 386): im = im.crop((0, 0, 384, 372))  # tira a linha branca do rodapé do site
    elif max(im.size) > 1000: im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)  # fotos grandes: 2x efetivo
    r = up(im); s = min(1.0, 2400 / max(r.size))
    if s < 1: r = r.resize((round(r.width * s), round(r.height * s)), Image.LANCZOS)
    r.save(os.path.join(outd, os.path.basename(f)), quality=93); print(f, im.size, "->", r.size, flush=True)
