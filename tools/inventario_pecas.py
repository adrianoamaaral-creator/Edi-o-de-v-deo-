"""Inventário das peças criadas em todos os ramos (sessões do Claude) deste repositório.

Uso: python3 tools/inventario_pecas.py <caminho-do-repo>  > pecas.json

Varre todos os ramos remotos (rode `git fetch origin '+refs/heads/*:refs/remotes/origin/*'` antes),
pega só as peças de postagem (vídeos, capas e carrosséis em output/ e videos/, e vídeos soltos na raiz),
junta as variações da mesma peça (narração, sem música, TikTok, v2...) e diz a marca de cada uma.
"""
import json
import re
import subprocess
import sys

REPO_URL = "adrianoamaaral-creator/Edi-o-de-v-deo-"

# Marca por palavra-chave no caminho do arquivo (a primeira que bater vale).
MARCAS = [
    (r"concept_hair", "Concept Hair"),
    (r"flor_?de_?lotus|flor_lotus|semijoias|terno_vs_costume|capa_reel_desfile|capa_reel_detalhes|carrossel_detalhes", "Flor de Lótus"),
    (r"(^|/)bb_|hyaluron|hidragloss|glosario|labios|carrossel_mitos", "BB Lips"),
    (r"academia", "Academia"),
    (r"nord-cinnamon|nord_cinnamon", "Nord Cinnamon"),
    (r"output/gustavo/", "Gustavo (dicas de trânsito)"),
    (r"output/infantil/", "Infantil (episódios)"),
    (r"regras_do_posto", "Regras do Posto"),
    (r"^videos/", "Como funciona (curiosidades)"),
]

MEDIA = re.compile(r"\.(mp4|mov|jpg|jpeg|png|webp)$", re.I)
IGNORAR = re.compile(
    r"(^|/)(assets|tools|frames|tmp|img|_work|work|cache)(/|$)|previa|prévia|preview|amostra|sample|"
    r"exemplo_estilo|recortes|simulacao|_frame|thumb|poster",
    re.I,
)
# Sufixos de variação: arquivos que só diferem por eles são a mesma peça.
VARIACAO = re.compile(
    r"([_-](hq|final|sem[_-]?musica|sem[_-]?audio|sin[_-]?audio|narracion|narracao|com[_-]?locucao|locucao|"
    r"musica|tiktok|stories|reels|animado|v\d+|miniatura|feed[_-]4x5|estilo[_-]perfil))+$",
    re.I,
)


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=True).stdout


def e_peca(path):
    if not MEDIA.search(path) or IGNORAR.search(path):
        return False
    top = path.split("/")[0]
    if "/" not in path:
        return path.lower().endswith((".mp4", ".mov"))
    if top not in ("output", "videos"):
        return False
    # Imagens soltas em output/ só contam se forem capas ou carrosséis.
    if not path.lower().endswith((".mp4", ".mov")):
        return bool(re.search(r"capa|carrossel|miniatura", path, re.I))
    return True


def chave(path):
    pasta, nome = path.rsplit("/", 1) if "/" in path else ("", path)
    if re.search(r"carrossel", pasta, re.I):
        return pasta  # um carrossel inteiro é uma peça
    base = re.sub(r"\.\w+$", "", nome)
    base = VARIACAO.sub("", base)
    if "/" not in path:
        base = re.sub(r"^(reels|previa)[_-]", "", base, flags=re.I)
    return (pasta + "/" if pasta else "") + base.lower()


def marca(path):
    for rx, nome in MARCAS:
        if re.search(rx, path, re.I):
            return nome
    return "Outros"


def titulo(k):
    nome = k.rsplit("/", 1)[-1]
    nome = re.sub(r"^(bb|flor_?de_?lotus|flor_de_lotus|concept_hair|academia)[_-]", "", nome, flags=re.I)
    nome = re.sub(r"[_-]+", " ", nome).strip()
    return nome[:1].upper() + nome[1:]


def slug(k):
    return re.sub(r"[^a-z0-9]+", "-", k.lower()).strip("-")[:120]


def main(repo):
    pecas = {}
    ramos = [r for r in git(repo, "for-each-ref", "--format=%(refname:short)", "refs/remotes/origin/").split()
             if not r.endswith("/HEAD")]
    for ramo in ramos:
        nome_ramo = ramo.split("/", 1)[1]
        log = git(repo, "log", ramo, "--reverse", "--diff-filter=AM", "--name-status", "--format=@@%H|%aI|%s", "--")
        commit = None
        for linha in log.splitlines():
            if linha.startswith("@@"):
                commit = linha[2:].split("|", 2)
                continue
            if not linha.strip():
                continue
            _, path = linha.split("\t", 1)
            if not e_peca(path):
                continue
            k = chave(path)
            p = pecas.setdefault(k, {
                "id": slug(k), "titulo": titulo(k), "marca": marca(path),
                "criado": commit[1], "atualizado": commit[1], "ramo": nome_ramo, "arquivos": {},
            })
            if commit[1] < p["criado"]:
                p["criado"], p["ramo"] = commit[1], nome_ramo
            if commit[1] >= p["atualizado"]:
                p["atualizado"] = commit[1]
            arq = p["arquivos"].get(path)
            if arq is None or commit[1] > arq["data"] or (commit[1] == arq["data"] and nome_ramo == p["ramo"]):
                p["arquivos"][path] = {
                    "caminho": path, "data": commit[1],
                    "url": f"https://raw.githubusercontent.com/{REPO_URL}/{nome_ramo}/{path}",
                }
    # O link precisa apontar para um ramo onde o arquivo ainda existe hoje.
    na_ponta = {r.split("/", 1)[1]: set(git(repo, "ls-tree", "-r", "--name-only", r).splitlines()) for r in ramos}
    for p in pecas.values():
        for path, a in list(p["arquivos"].items()):
            ramo_url = a["url"].split(f"{REPO_URL}/", 1)[1][: -len(path) - 1]
            if path not in na_ponta.get(ramo_url, ()):
                outro = next((r for r in sorted(na_ponta) if path in na_ponta[r]), None)
                if outro is None:
                    del p["arquivos"][path]  # apagado em todos os ramos
                    continue
                a["url"] = f"https://raw.githubusercontent.com/{REPO_URL}/{outro}/{path}"
    # Sem palavra-chave no nome: usa a marca mais comum das outras peças da mesma sessão (ramo).
    por_ramo = {}
    for p in pecas.values():
        if p["marca"] != "Outros":
            por_ramo.setdefault(p["ramo"], []).append(p["marca"])
    for p in pecas.values():
        if p["marca"] == "Outros" and por_ramo.get(p["ramo"]):
            marcas = por_ramo[p["ramo"]]
            p["marca"] = max(set(marcas), key=marcas.count)
    saida = []
    for p in pecas.values():
        if not p["arquivos"]:
            continue
        arqs = sorted(p["arquivos"].values(), key=lambda a: a["caminho"])
        # Das versões v1, v2... fica só a mais recente.
        versoes = {}
        for a in arqs:
            m = re.match(r"(.*)[_-]v(\d+)(\.\w+)$", a["caminho"], re.I)
            base = (m.group(1) + m.group(3)) if m else a["caminho"]
            n = int(m.group(2)) if m else 1
            if base not in versoes or n >= versoes[base][0]:
                versoes[base] = (n, a)
        p["arquivos"] = [{"caminho": a["caminho"], "url": a["url"]} for _, a in versoes.values()]
        saida.append(p)
    saida.sort(key=lambda p: p["criado"])
    json.dump(saida, sys.stdout, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
