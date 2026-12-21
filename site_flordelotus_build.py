# Gera a versão pública (Netlify) a partir de catalogo/catalogo.html
import json,re,os,glob
from PIL import Image,ImageOps
S='/home/user/Edi-o-de-v-deo-/site_flordelotus'
s=open('catalogo/catalogo.html').read()
st=json.loads(re.search(r'id="dados">(.*?)</script>',s,re.S).group(1))
src={}
for f in glob.glob('artifact-files/*/*.jpg'): src[os.path.basename(f)[:-4]]=f
for f in glob.glob('assetsrc/*.jpg'): src[os.path.basename(f)[:-4]]=f
need=set()
for p in st['produtos']:
    fid=p['foto']; need.add(fid); out=f'{S}/fotos/{fid}.jpg'
    if os.path.exists(out): continue
    im=ImageOps.exif_transpose(Image.open(src[fid])).convert('RGB'); im.thumbnail((1000,1000)); im.save(out,quality=80,optimize=True); print('nova foto',p['ref'])
for f in glob.glob(S+'/fotos/*.jpg'):
    if os.path.basename(f)[:-4] not in need: os.remove(f); print('removida',f)
s=s.replace('function imgUrl(id){ return id ? "/_blob/" + encodeURIComponent(id) : ""; }','function imgUrl(id){ return id ? "fotos/" + encodeURIComponent(id) + ".jpg" : ""; }',1)
s=s.replace('/_blob/2555d196bbff5ae276c1361c590a68f7','logo.png').replace('/_blob/b1eb9854d9fd5421bbc84c0fdc717452','lotus.png')
assert '/_blob/' not in s
head=('<!doctype html>\n<html lang="pt-BR">\n<head>\n<meta charset="utf-8">\n'
 '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
 '<meta name="description" content="Catálogo Flor De Lótus – Trajes de Aluguel. Vestidos de festa, noivas, daminhas, ternos e acessórios. Encontre o vestido dos seus sonhos!">\n'
 '<meta property="og:title" content="Flor De Lótus – Trajes de Aluguel">\n'
 '<meta property="og:description" content="Veja nosso catálogo de vestidos, noivas, ternos e acessórios para aluguel.">\n'
 '<meta property="og:type" content="website">\n<meta name="theme-color" content="#0a0909">\n'
 '<link rel="icon" type="image/png" href="lotus.png">\n<link rel="apple-touch-icon" href="lotus.png">\n'
 '<style>body{margin:0;background:#0a0909}img{max-width:100%}[hidden]{display:none!important}</style>\n')
s=s.replace('<meta name="claude:viewport-fit-sides" content="cover">\n','',1)
s=s.replace('<title>Flor de Lótus</title>','<title>Flor De Lótus – Trajes de Aluguel</title>',1)
i=s.index('</style>')+len('</style>')
open(f'{S}/index.html','w').write(head+s[:i]+'\n</head>\n<body>\n'+s[i:]+'\n</body>\n</html>\n')
print(len(st['produtos']),'itens;',len(glob.glob(S+'/fotos/*.jpg')),'fotos')
