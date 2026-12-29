---
name: reel-sky-card
description: "Edita talking-head vertical (9:16) no estilo \"Sky Card\": apresentador recortado sobre céu lilás-azul com bolhas de luz, cartão de interface escuro (lista com checks, barra de progresso, número contando, código digitando ou print) flutuando acima da cabeça, legenda de 1–2 palavras entre o cartão e a cabeça com destaque verde ou azul itálico, e cenas azul-marinho com cartão grande e legenda itálica caixa-alta, trocadas com clarão de luz. Use quando pedirem esse estilo ou \"Sky Card\"."
---

# Reel Sky Card

Tudo que a skill precisa está nesta pasta. Rode os comandos a partir dela; cada job fica em `projetos/<nome>/` do kit.

## O estilo
- **Cena `sky` (base, ~65% do vídeo):** fundo em degradê vertical lilás #A2ACEC → azul-céu #B4D6F3, com 3 bolhas de luz brancas e desfocadas flutuando devagar. O apresentador vem **recortado do fundo original**, ocupando a metade de baixo (a cabeça começa por volta de y=950), com aproximação lenta de 2%.
  - Cartão escuro #1D1F24, cantos de 26 px e sombra azulada, de x=120 a 960 e a partir de y=250. Entra com mola e desfoque (0,45 s); depois as linhas entram em sequência, os checks verdes saltam, a barra enche e o número conta.
  - Legenda em y≈860, entre o cartão e a cabeça: 1 ou 2 palavras por vez, preta, Inter Bold 64 px em minúscula (`low`) ou Inter ExtraBold Itálico 70 px em CAIXA-ALTA (`caps`).
  - Destaques: `hl` deixa a palavra verde #4BF08A; `hl2`, azul itálico #3F6BFF.
- **Cena `dark` (de 3 a 5 por vídeo, nos momentos de prova ou número):** fundo azul-marinho #0B1119 com brilho azul no alto. O cartão grande entra no centro deslizando da direita com desfoque de movimento e dá zoom leve; a legenda fica embaixo, em itálico CAIXA-ALTA branca. Não há rosto nessa cena: a voz continua por baixo.
- **Transição:** corte seco. Quando `flash: true`, um clarão branco atravessa a tela (0,4 s); use só na entrada das cenas `dark`.
- **Cartões** (`card.tipo`):
  - `lista`: `titulo`, `itens`, `checks`, `progresso` e `destaque` (linha amarela).
  - `numero`: conta de 0 até `numero`.
  - `codigo`: o texto vai sendo digitado.
  - `imagem`: um print (`src`).
  O conteúdo sempre mostra **o que está sendo falado**: o print do produto, a lista do que a pessoa recebe, o número que ela cita.
- **Áudio:** trilha baixa com ducking, whoosh na entrada e na saída das cenas `dark`, pop quando o cartão aparece.

## Requisitos
`pip install faster-whisper numpy playwright mediapipe`, depois `python -m playwright install chromium`, ffmpeg no PATH e, de preferência, `CHROME` apontando para o Google Chrome.

## Passo a passo (cada job na sua pasta; o original nunca é alterado)
1. **Tomadas.** Rode `python scripts/cortar.py BRUTO.mov JOB --transcrever` e escolha a última tomada boa de cada frase.
2. **Cortar.** Rode `python scripts/cortar.py BRUTO.mov JOB --trechos "ini-fim,..."`. Saem `voz.mp4` (sem pausas, 1,06x) e `palavras.json`.
3. **Recortar o apresentador.** Rode `python scripts/recortar.py JOB/voz.mp4 JOB/pessoa.webm` (cerca de 2 s por segundo de vídeo). Confira um quadro: se sobrar fundo, regrave com fundo liso ou use um recorte melhor (por exemplo, CapCut "remover fundo") salvo como `pessoa.webm` com alfa.
4. **Plano.** Copie `exemplos/plano.json` para o JOB e edite:
   - `cenas`: uma a cada 3 a 6 s. Cada cena começa na `frase` indicada (copie as palavras exatas de `palavras.json`) e vai até a próxima. Use `tipo` `sky` ou `dark` (`dark` sempre com `"flash": true`), escolha o `estilo` e monte o `card`.
   - `destaques`: no máximo 1 palavra a cada 2 cenas, como `{"palavra": "hl"}`.
   - `correcoes`: erros do Whisper que aparecem na legenda.
5. **Montar.** Rode `python scripts/montar_spec.py JOB` e confira a lista de cenas.
6. **Quadros.** Rode `python motor/render.py JOB/spec.json JOB/x.mp4 --stills 1,5,9` e confira: o cartão não pode cobrir a cabeça, a legenda não pode encostar no cartão e o texto não pode passar da borda.
7. **Render e mixagem.** Rode `python motor/render.py JOB/spec.json JOB/mudo.mp4` e depois `python scripts/mixar.py JOB JOB/mudo.mp4 JOB/final.mp4 --trilha musica.mp3 --sfx pasta_sfx`. A pasta de SFX precisa ter `whoosh.wav` e `pop.wav` (grátis em soundza.com).
8. **Checar.** Retranscreva o `final.mp4`. Confira se nada que aparece nos cartões contradiz a fala (preço, prazo, número).

## Ajustes
- Cores ficam nas variáveis CSS do topo de `motor/engine.html` (`--sky1`, `--sky2`, `--navy`, `--hl`, `--hl2`).
- Posição do apresentador: na cena, `desce` (padrão 330 px) e `escala` (padrão 0,92). Altura do cartão: `cardY`. Altura da legenda: `capY`.
- O tempo é só `window.__T`; nada de `requestAnimationFrame`.
- Fontes Inter (OFL) em `motor/fonts/`.
