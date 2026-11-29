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
As vozes ficam em `voz.py`: `narrador` é a voz normal, e `lulu` usa a mesma voz com o tom mais agudo.

## Arquivos

- `voz.py`: gera a narração por fala, mede o tempo exato de cada uma e grava `linha_tempo.json` (com a abertura de boca quadro a quadro, para a sincronia labial)
- `musica.py`: trilha alegre (ukulele, xilofone, palmas) e efeitos (pop, brilho, passos) nos tempos certos
- `animar.py`: desenha e anima tudo, usando vários núcleos do processador
- `render.sh`: junta tudo; a música abaixa sozinha quando alguém fala

## Antes de publicar (YouTube)

- No upload, marque **"Sim, é conteúdo para crianças"**. É obrigatório pela COPPA para esse público.
- Desenho animado não precisa do aviso de "conteúdo alterado/sintético", que é só para conteúdo realista.
- Para monetizar, o YouTube penaliza conteúdo repetitivo ou produzido em massa. Varie temas, roteiros e cenários a cada episódio e mantenha um valor educativo claro.
