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
- `render_aviao.py` sincroniza as cenas automaticamente pelas pausas da narração.
  Use esse script como base para os próximos vídeos.
