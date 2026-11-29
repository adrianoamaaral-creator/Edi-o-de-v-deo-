# Instruções do projeto

Projeto de vídeos curtos (Reels / TikTok / Shorts) para um perfil "dark" de curiosidades, no estilo "Como funciona".

## Regras do usuário
- **Sempre que criar um vídeo, criar também a legenda para postar** e salvá-la em `videos/legenda-<tema>.txt`.
  A legenda deve ter:
  - uma versão completa para o Instagram: gancho nas 2 primeiras linhas, explicação em tópicos, chamada para teste ou comentário, "salva/manda pra alguém" e hashtags;
  - uma versão curta para o TikTok;
  - uma sugestão de comentário fixado.
- Responder em português do Brasil.

## Como os vídeos são feitos
- A narração é gerada pelo usuário no ElevenLabs, com a voz Roger (Stability 50%, Similarity 75%).
- `videos/render_*.py` renderizam os vídeos verticais (1080x1920) com Pillow + ffmpeg.
  Cada um gera uma versão com batida de fundo e outra sem música.
- `videos/motor.py` é o motor compartilhado: sincronia automática pelas pausas da narração,
  legenda karaokê, câmera, figurinhas e áudio.
  Novos vídeos devem herdar de `motor.Video`, como em `render_microondas.py`.
- Fluxo de um vídeo novo:
  1. escrever `videos/<tema>-narracao.txt` e a legenda;
  2. gerar uma prévia sem voz;
  3. o usuário manda o MP3;
  4. rodar `python3 render_<tema>.py <tema>-narracao.mp3`.
