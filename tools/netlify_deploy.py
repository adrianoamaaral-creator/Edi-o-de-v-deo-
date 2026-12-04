"""Publica uma pasta num site do Netlify (deploy por digest: só envia arquivos alterados).
Uso: python3 tools/netlify_deploy.py PASTA SITE_ID
O token é injetado pelo proxy do ambiente (não precisa de variável)."""
import hashlib, json, os, sys, urllib.request

API = "https://api.netlify.com/api/v1"
folder, site = sys.argv[1], sys.argv[2]
SKIP = {"preview.png"}

def req(method, url, data=None, ctype="application/json"):
    r = urllib.request.Request(url, data=data, method=method,
        headers={"Content-Type": ctype, "Authorization": "Bearer proxy-injected"})
    with urllib.request.urlopen(r, timeout=120) as resp:
        return json.loads(resp.read() or b"null")

files = {}
for root, _, names in os.walk(folder):
    for n in names:
        if n in SKIP or n.endswith((".zip", "_full.jpg")): continue
        p = os.path.join(root, n); rel = "/" + os.path.relpath(p, folder)
        files[rel] = (p, hashlib.sha1(open(p, "rb").read()).hexdigest())

dep = req("POST", f"{API}/sites/{site}/deploys",
          json.dumps({"files": {k: v[1] for k, v in files.items()}}).encode())
need = set(dep.get("required", []))
for rel, (p, sha) in files.items():
    if sha in need:
        req("PUT", f"{API}/deploys/{dep['id']}/files{rel}", open(p, "rb").read(), "application/octet-stream")
        print("enviado", rel)
print("deploy", dep["id"], "->", dep.get("ssl_url") or dep.get("url"))
