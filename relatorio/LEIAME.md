# Relatório diário de peças

- Página do checklist (privada, no Claude): https://claude.ai/artifact/UYc82xmZLyUGcG1vxqMEd8
  Slug do artefato: `df1071e7-c9f6-4798-ac84-06c5aa9072c3`; cada peça é um documento em `pecas/<id>`
  com `titulo, marca, criado, atualizado, ramo, arquivos[], salvo, postado, descartado`; `meta/info.atualizado`.
- `tools/inventario_pecas.py` varre todos os ramos do repositório e lista as peças (vídeos, capas, carrosséis)
  agrupadas por marca. Para uma marca nova, acrescente a palavra-chave em `MARCAS`.
- Uma tarefa agendada roda todo dia às 19:38 (Brasília): atualiza o inventário, cadastra as peças novas na página
  e manda o resumo do que falta salvar no celular ou postar.
