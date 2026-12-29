---
name: entender-pedido
description: Porta de entrada de todo pedido do aluno. Entende o que ele quer (mesmo pedido vago como "deixa bonito", "encurta", "faz um vídeo sobre X"), preenche o briefing a partir do contexto, pergunta só o que falta e é decisão dele (no máximo 3 perguntas com opções, uma vez), escolhe a skill certa e registra o que ele aprovou ou reprovou para acertar mais na próxima. Use no início de qualquer pedido de edição, motion, corte, cópia de estilo ou revisão.
---

# Entender o pedido

O aluno não é técnico. Ele diz o resultado que quer; você traduz em briefing e escolhe o caminho. **Nunca peça o que dá para descobrir sozinho** (duração, resolução, fala, idioma, estilo padrão).

## 1. Ler antes de perguntar
0. **Qual marca?** O pedido ou o briefing diz (`Marca: <nome>` → `marcas/<nome>/`); sem isso, `marca/`. Daqui em diante, "a marca" é essa pasta. Marca nova: copie `marcas/_modelo/` (ver `marcas/README.md`).
1. `MEMORY.md` da marca (regras ativas) e `design.md` (cores, fontes, tom, CTA, estilo padrão, o que ele nunca quer).
2. `gosto.md` da marca (o que ele já aprovou e reprovou). **Estilo reprovado não volta.** Se o pedido cita produto, preço ou oferta, confira `memoria/fatos.md`; antes de repetir um formato, veja `memoria/conhecimento.md`.
3. O material: `node scripts/verificar.mjs "<arquivo>" --rapido` (duração, formato, folha de quadros). Se for vídeo falado e longo, leia a transcrição antes de decidir o formato.
4. Se ele citou referência (link, ID da biblioteca, projeto antigo), abra.

## 2. Classificar o pedido

Para um formato específico, consulte o [catálogo do kit](../../../SKILLS.md) e leia o SKILL.md da pasta indicada. Dê prioridade ao formato pedido. Combine-o com o fluxo de edição, direção ou revisão abaixo. Use só uma das duas cópias da skill.

| O aluno diz | Caminho |
|---|---|
| "edita", "corta", "legenda", "tira as pausas", manda um vídeo falado | `editar-video` |
| "encurta", "deixa mais rápido", vídeo longo (> 3 min) para YouTube | `editar-video` em modo longo: corte de pausas, tomadas repetidas, esperas e telas mortas; proponha a estrutura antes (ver abaixo) |
| "faz cortes", "reels dessa live/aula/podcast" | `editar-video` com `estilos/aula-split.md` (ou o estilo dele), um projeto por corte; escolha os trechos com gancho forte |
| "faz um motion / vinheta / anúncio animado / vídeo de lançamento" | `diretor-criativo` → executor (`motion-design`, `motion-graphics-pro` ou `templates/motion-3d/`) |
| "quero que fique premium / bem elaborado", vídeo com muitas cenas gráficas | `diretor-criativo` antes do executor |
| "copia o estilo deste vídeo" (para usar nos vídeos dele) | `copiar-estilo` |
| "faz igual a esse vídeo, com os mesmos efeitos", "reconstrói" | `reconstruir-video` |
| "põe b-roll", roteiro cita notícia, marca, pessoa ou dado | `editar-video`; use arquivos fornecidos ou material externo com direitos confirmados e origem registrada |
| "muda tal coisa" num vídeo já feito | edite o projeto existente |
| "me ajuda a gravar", "faz o roteiro" | escreva o roteiro (gancho, passos, CTA), sem editar nada |

Pedido com duas partes (ex.: "corta e faz uma vinheta") → faça as duas, cada uma na sua skill.

## 3. Briefing (`projetos/<nome>/briefing.md`)
Preencha com o que já sabe e marque `(proposta)` no que você decidiu:
```
Marca: (nome da pasta em marcas/, ou "principal" para marca/)
Objetivo: (vender, ensinar, engajar, anunciar)
Plataforma e formato: (Reels/Shorts/TikTok 9:16 · YouTube 16:9 · ambos)
Duração alvo:
Público:
Mensagem principal / gancho:
CTA:
Estilo ou referência:
Precisa de: (legenda, b-roll, motion, música, SFX, capa)
Nunca: (do design.md e do gosto.md da marca)
```

## 4. Perguntar só o que falta
Pergunte **uma vez**, numa mensagem, no máximo 3 perguntas, cada uma com opções e a sua recomendação primeiro. Só pergunte o que muda o resultado e é decisão dele: objetivo, CTA, qual de dois finais, estilo quando não há padrão. Se ele disser "você decide", decida e registre como proposta.

### Vídeo longo → tutorial curto
Antes de cortar, mostre a estrutura proposta em tabela (tempo · conteúdo · trecho do bruto) e a duração estimada. Cortes típicos: esperas de carregamento, tentativas que falharam, busca por menus, autorizações repetidas, assuntos fora do tema. Se faltar uma frase de ligação, escreva-a e diga ao aluno que ele pode gravar.

## 5. Depois da entrega: registrar na memória da marca
- Aprovou ou reprovou algo → uma linha no `gosto.md` (data, o quê, por quê, com as palavras dele). Na próxima edição isso vale como regra. Regra nova contra regra velha: vale a mais nova; avise qual substituiu.
- O motivo que serve para os próximos vídeos → `memoria/conhecimento.md`.
- Fato confirmado (produto, preço, link, público) → `memoria/fatos.md`.
- Vídeo entregue → linha em `memoria/entregas.md` (data, projeto, arquivo, resultado).
- Regra que virou essencial → `MEMORY.md` (mantenha curto).
Se a marca ainda não tem `MEMORY.md` ou `memoria/`, copie de `marcas/_modelo/`.
