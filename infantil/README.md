# Canal infantil animado — feito com Claude

Fábrica de episódios de desenho educativo. O **Claude escreve o roteiro**, e o resto é automático:
narração → trilha e efeitos → animação → MP4 em 1080p, mais a miniatura, as legendas e o texto do YouTube.

Tudo é original e gerado aqui mesmo. A personagem, o cenário e as frutas são desenhados em código, a música é composta em código
e a voz vem do Piper TTS, que roda offline e é gratuito. Não depende de nenhum serviço pago.

## Como gerar um episódio

```bash
pip install piper-tts pillow numpy      # uma vez (ffmpeg também precisa estar instalado)
infantil/render.sh infantil/episodios/ep01_lulu_conta_ate_5.json
```

O que sai em `output/infantil/`:

| arquivo | uso |
|---|---|
| `epXX.mp4` | vídeo 1920×1080, 30 fps, pronto para subir |
| `epXX_miniatura.jpg` | miniatura 1280×720 |
| `epXX_legendas.srt` | legendas (enviar no YouTube Studio → Legendas) |
| `epXX_youtube.txt` | título, descrição e tags |

## Como criar um episódio novo com o Claude

Peça assim ao Claude Code neste repositório:

> Crie o episódio `ep02` da Lulu ensinando **as cores** (vermelho, azul, amarelo, verde),
> no mesmo formato de `infantil/episodios/ep01_lulu_conta_ate_5.json`, para crianças de 2 a 5 anos,
> com frases curtas, repetição e um final comemorando. Depois renderize e me mostre os quadros.

O roteiro é um JSON com cenas. Os tipos que o animador já conhece:

- `abertura`: título do episódio com a voz do narrador
- `entrada`: a Lulu entra andando e se apresenta
- `contar`: uma fruta (`maca`, `banana`, `laranja`, `morango`, `uva`), a quantidade `n`, a contagem falada e o número grande no final
- `recapitular`: conta tudo de novo e monta um "gráfico" de frutas
- `final`: confete, "Parabéns!" e a Lulu acenando tchau

Para outros temas (cores, formas, animais, letras, hábitos), peça ao Claude um tipo de cena novo em `animar.py`.

### Bebê Téo: rotinas passo a passo (`animar_bebe.py`)

O episódio `ep02_bebe_teo_se_cuida.json` usa outro animador (campo `"animador"`). O Bebê Téo tem braços articulados:
para cada cena basta definir onde as mãos ficam, e os cotovelos se ajustam sozinhos. Também tem rosto expressivo
(feliz, surpreso, piscando, sorriso com dentinhos), água, bolhas, espuma, brilhos, confete e uma barra de etapas que vai marcando ✓.

Cenas que ele já sabe fazer: `abertura`, `oi`, `molhar`, `sabao`, `esfregar`, `enxaguar`, `secar`, `pasta`, `escovar`, `cuspir`, `final`.
Para ensinar algo novo (calçar o sapato, guardar os brinquedos, comer frutas, ir dormir), peça ao Claude as cenas novas.

As vozes ficam em `voz.py`: `narrador` é a voz normal; `lulu`, `bebe`, `pipoca` e `feijao` usam a mesma voz com o tom mais agudo; `papai` é a voz normal.

### Família Capivara: histórias em família (`animar_familia.py`)

Estilo inspirado nos desenhos de família contemporâneos, mas com personagens 100% originais: cores chapadas, sem contorno,
formas macias, brincadeira inventada pela criança com o pai entrando no faz-de-conta, humor e um final carinhoso.
Os personagens são a **Pipoca** (6 anos, florzinha), o **Feijão** (2 anos) e o **Papai** (de óculos).

- Cada personagem tem esqueleto (quadril, joelho, ombro, cotovelo) e poses prontas: `flamingo`, `pensador`, `bailarina`, `apontar`, `vibrar`, `triste`, `comer`…
- A câmera corta para quem está falando (campo `"cam"` em cada fala: `pipoca`, `papai`, `feijao`, `papai_feijao`, `geral`…).
- Cada um tem a própria voz e a boca se mexe só quando ele fala.
- Para não copiar marcas registradas, nunca use nomes, personagens, casa ou música de desenhos existentes. Use só o estilo geral.

### Historinhas da Bia: visual "3D" (`animar_bia.py`)

Inspirado nos desenhos 3D de historinhas do dia a dia, com personagens originais: a **Bia** (3 anos, cabelo cacheado com dois puxinhos)
e a **Vovó Nena** (óculos vermelhos, cabelo branquinho). Cada parte do corpo é desenhada e depois recebe volume
(luz, sombra e brilho), por `desenho.inflar`. Os olhos são grandes e brilhantes, com lágrimas, corações e brinquedos que voam e quicam até a "casinha".
As vozes `bia` e `vovo` usam uma voz feminina (Kokoro TTS, offline), baixada sozinha pelo `render.sh`.

## Arquivos

- `voz.py`: gera a narração por fala, mede o tempo exato de cada uma e grava `linha_tempo.json` (com a abertura de boca quadro a quadro, para a sincronia labial)
- `musica.py`: trilha alegre (ukulele, xilofone, palmas) e efeitos (pop, brilho, passos) nos tempos certos
- `animar.py`: animador da Lulu (contagem)
- `animar_bebe.py`: animador do Bebê Téo (rotinas)
- `animar_familia.py`: animador da Família Capivara (histórias)
- `animar_bia.py`: animador das Historinhas da Bia (visual 3D)
- `desenho.py`: funções de desenho compartilhadas
- `render.sh`: junta tudo; a música abaixa sozinha quando alguém fala

## Antes de publicar (YouTube)

- No upload, marque **"Sim, é conteúdo para crianças"**. É obrigatório pela COPPA para esse público.
- Desenho animado não precisa do aviso de "conteúdo alterado/sintético", que é só para conteúdo realista.
- Para monetizar, o YouTube penaliza conteúdo repetitivo ou produzido em massa. Varie temas, roteiros e cenários a cada episódio e mantenha um valor educativo claro.
