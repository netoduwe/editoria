---
name: reconstruir-video
description: Pega qualquer vídeo de referência (link do Instagram, TikTok, YouTube ou arquivo), decupa o vídeo inteiro plano a plano (câmera, zoom, transições, entrada e saída de texto, cenário, assets) e reconstrói do zero com os mesmos efeitos em motion por código, auditando quadro a quadro contra o original até bater. Use quando pedirem para recriar, copiar, reconstruir ou aprender a fazer um vídeo "igual a este", ou para extrair os efeitos e transições de uma referência.
---

# Reconstruir vídeo a partir de uma referência

> **No kit:** rode os comandos de dentro de `.agents/skills/reconstruir-video/` e use `projetos/<nome>` (caminho absoluto) como JOB. Diferente do `copiar-estilo` (que aprende a linguagem e edita os vídeos do aluno no HyperFrames), esta skill refaz um vídeo **cena a cena** no motor de cenas. A referência é só estudo: o vídeo final leva a locução, a marca e os assets do aluno. Estilo pronto incluído: `estilos-prontos/kinetic-glass/` (16:9, 100% motion). No macOS/Linux, defina `CHROME` com o caminho do Chrome antes de renderizar.

Isto não é um template. É o **processo** para transformar qualquer referência em um vídeo reconstruído com os mesmos efeitos e, no fim, em um estilo reutilizável. O que define a qualidade é a regra de cobertura total: **nenhum segundo da referência fica sem análise e nenhum segundo da reconstrução fica sem auditoria.**

## Papéis (com um agente só, ele faz tudo, na mesma ordem)
- **Analista (visão multimodal):** preenche as fichas de decupagem e revisa o lado a lado.
- **Diretor de arte:** gera fotos, cenários e aparelhos (tela verde #00FF00 quando a cena acontece dentro de uma tela).
- **Editor:** transforma fichas em cenas no motor, renderiza, audita e corrige.

## Requisitos (máquina zerada: rode `instalar.ps1`, depois `python scripts/verificar.py`)
Python 3.10+, `pip install faster-whisper numpy pillow playwright`, `python -m playwright install chromium`, ffmpeg e yt-dlp no PATH, e `CHROME` apontando para o Google Chrome. Opcional: um gerador de imagens para os assets.

## Etapas (cada referência numa pasta JOB; nada pula etapa)

### 1. Preparar
`python scripts/preparar.py LINK_OU_ARQUIVO JOB` baixa a referência (`ref.mp4`), registra resolução, fps e duração (`info.txt`) e transcreve palavra a palavra com tempo (`palavras.json`). A fala é o relógio de tudo: cada cena, palavra e movimento é ancorado no segundo em que é dito.

### 2. Decupar o vídeo inteiro
`python scripts/decupar.py JOB/ref.mp4 JOB/decupagem` divide a referência em planos de no máximo 2 s, cortando também em cada troca de cena. Para cada plano saem uma folha densa (`planos/pNN.jpg`, 1 quadro a cada 4, com número do quadro e segundo) e uma ficha vazia em `fichas.json`. `INDICE.md` lista todos.

### 2b. Medir a câmera quadro a quadro
`python scripts/camera.py JOB/ref.mp4 JOB/camera` mede, por fluxo óptico em todos os quadros, cada zoom, scroll lateral/vertical, rotação e corte, com segundo e intensidade (`CAMERA.md`, `camera.png`). Isso pega o que folha de quadros não mostra: zoom durante a digitação, scroll lateral, push lento, chicote. Cada movimento da lista precisa aparecer numa ficha. Uma cena pode copiar a curva medida direto com `"camRef": true` (ou 0–1 para intensidade) quando o layout dela bate com o da referência.

### 2c. Pré-preencher as fichas
`python scripts/pre_fichas.py JOB` preenche em cada ficha o que dá para medir: fala do plano, cortes e movimentos de câmera medidos. O analista multimodal só completa a parte visual (lista `pendente_visual`), em vez de começar do zero.

### 3. Preencher todas as fichas
O analista abre cada folha e preenche a ficha no formato de `DECUPAGEM.md`. Para cada plano, anote o **segundo exato** de cada um destes pontos:
- **Cenário e camadas:** o que é foto, o que é interface, o que está dentro de qual tela.
- **Câmera:** cada movimento com início, fim, zoom, rotação X/Y/Z, ponto de foco (ex.: "canto esquerdo do campo de prompt") e desfoque de movimento.
- **Texto:** onde fica, fonte, tamanho e cor; como entra (desfoque, deslize, digitado, letra voando) e como sai; se acumula ou troca.
- **Transição de entrada e de saída:** corte, chicote, zoom, recuo, mergulho em tela, giro 3D, clarão, objeto que cresce e vira a próxima cena.
- **Detalhes:** cursor, cliques, teclado, notificações, números contando, ícones reais, idioma da interface.
- **Assets** necessários.

Marque `"feito": true` em cada ficha. **A reconstrução só começa com 100% das fichas feitas.** Na dúvida, extraia mais quadros do trecho: `ffmpeg -ss INI -t DUR -i ref.mp4 -vf "fps=10,scale=480:-1,tile=5x4" folha.jpg`.

### 4. Assets
Gere as fotos pedidas nas fichas. Para cena dentro de aparelho (notebook, monitor, celular), gere a foto com a tela verde chapada (#00FF00) e rode `python scripts/tela_verde.py foto.png motor-base/img/nome.png`; o script imprime o retângulo `tela` para o plano. Combine a paleta com a referência (ex.: deserto lilás, não laranja).

### 5. Plano e motor
Copie `motor-base/` para o JOB (ou use direto). Monte `plano.json` com uma cena por ficha. `frase` é o início da fala copiado de `palavras.json`, e os parâmetros vêm da ficha; veja `exemplo-plano.json`. Rode `python scripts/montar_spec.py JOB`.
- **Cenas prontas no motor** (`motor-base/engine.html`, objeto `C`):
  - **Fundos e texto:** `titulo` (texto cinético com entrada, reacomodação e saída) e `cinetico` (letras voando de uma barra até o título).
  - **Interfaces:** `desktop` (papel de parede → recuo até o notebook → janela abre → mergulho inclinado no prompt), `janela` (prompt digitado → conversa com resposta e card), `notif`, `busca`, `slider` e `abas` (destaque segue a fala; bolinha que cresce e vira a próxima cena).
  - **Seletor e dock:** `seletor` (números com círculo) e `dock` (ícones ampliando, X riscando).
  - **Cenas com aparelho:** `moldura` (foto com tela: a câmera recua revelando ou mergulha na tela, e as molduras podem ser aninhadas), `laptop` e `celular` (comentários do Instagram, teclado digitando, postagem).
  - **Outras:** `notas` (quadro de cortiça com fio e carimbo).
  - **Transições (`entrada`):** `chicote`, `zoom`, `recua`, `giro` e `corte`, além do encaixe contínuo da `moldura` e do `desktop`.
- **Efeito que nenhuma cena faz:** crie um tipo novo em `C` com `html(s)` e `upd(el, s, t, p, D)`. O tempo vem só de `renderAt(t)`, nunca de `requestAnimationFrame`. Copie a ficha em código: os mesmos segundos, zooms, rotações e curvas. **É assim que a capacidade cresce:** cada referência nova deixa cenas novas no motor.

### 5b. Efeito que o motor não sabe fazer → cena `clipe`
Fumaça, partículas, quarto 3D, objeto real girando: gere um clipe curto (gerador de vídeo por IA, Blender ou recorte), extraia os quadros com `ffmpeg -i clipe.mp4 -vf fps=30 JOB/clipes/nome/%04d.jpg` e use no plano:
`{"tipo":"clipe","pasta":"clipes/nome","n":QUADROS,"fps":30}`. Com `"img"` e `"tela"`, o clipe roda dentro da tela de um aparelho. Depois, se o efeito voltar a aparecer em outros vídeos, vale virar cena de código.

### 6. Renderizar
- **Quadros de conferência:** `python motor-base/render.py JOB/spec.json JOB/x.mp4 --stills 1,5,9`.
- **Vídeo:** `python motor-base/render.py JOB/spec.json JOB/recriacao.mp4 --audio JOB/ref.mp4` (o áudio da referência só serve para comparar; não se publica a voz de outra pessoa).
- **Lado a lado:** `sh scripts/lado_a_lado.sh JOB/ref.mp4 JOB/recriacao.mp4 JOB/lado_a_lado.mp4`.

### 6b. Ciclo automático (substitui o ajuste manual de câmera)
`python scripts/ciclo.py JOB --rodadas 3` aplica a câmera medida do original em cada cena (`camRef`), renderiza, roda `revisar.py` e recalibra sozinho: se a cena corta elemento, a intensidade cai; se falta animação ou a câmera difere, a intensidade sobe. Repete até zerar os alertas ou acabar as rodadas e guarda a melhor rodada em `recriacao.mp4`, com o histórico em `ciclo.md`. Cenas com câmera própria (desktop, moldura, notas, celular) usam `"camRef": false`.

### 7. Auditar o vídeo inteiro
`python scripts/auditar.py JOB/ref.mp4 JOB/recriacao.mp4 JOB/auditoria` compara a cada 0,5 s a cor, a estrutura e o movimento de câmera. Ele gera:
- `RELATORIO.md`, com ✓ ou ❌ por janela;
- `reprovadas/jNN.jpg`, com a referência em cima e a recriação embaixo.

Abra **todas** as folhas reprovadas. Cada ❌ vira correção na ficha e no plano, ou uma justificativa escrita (ex.: foto diferente mas composição igual, asset que não dá para copiar). Re-renderize e audite de novo até não sobrar ❌ sem explicação. A métrica é pixel a pixel, então a decisão final sobre cada ❌ é do analista olhando a folha.

### 7b. Comparar a câmera
Rode `camera.py` também na recriação e `python scripts/comparar_camera.py JOB/camera/camera.json JOB/camera_rec/camera.json`: lista cada movimento da referência e se a recriação faz igual. A meta é 100%; a auditoria de pixels mede cor e foto, esta mede efeito.

### 7c. Passada de revisão quadro a quadro (obrigatória, no fim de TODA geração)
`python scripts/revisar.py JOB --ref JOB/ref.mp4 --rec JOB/recriacao.mp4` gera `revisao/REVISAO.md` com 3 checagens automáticas:
- **Elemento cortando ou encostado na borda:** mede no motor a posição de cada texto, cartão, ícone e aparelho a cada 0,1 s.
- **Falta animação:** a recriação fica parada enquanto a referência se mexe.
- **Câmera diferente:** zoom e pan com mesmo sentido e intensidade entre 0,5x e 2x.

Também gera `revisao/folhas/sNN.jpg`, uma folha por segundo com 6 quadros da referência em cima e 6 da recriação embaixo. O revisor multimodal abre **todas** as folhas e preenche a tabela de detalhes por segundo. **Critério de entrega:** zero alerta automático sem justificativa e a tabela humana preenchida sem pendência. Se sobrar algo, corrija, renderize e rode `revisar.py` de novo; o ciclo se repete até zerar.

### 8. Revisão e entrega
O analista assiste ao lado a lado inteiro e compara as transições em câmera lenta (`fps=8` nos trechos de troca). Só então se entrega, com:
- `recriacao.mp4`;
- `lado_a_lado.mp4`;
- `RELATORIO.md` da última auditoria;
- a lista do que ainda difere e o porquê.

### 9. Virar estilo reutilizável (opcional)
Para usar o estilo em vídeos próprios:
- troque o áudio da referência por uma locução própria;
- refaça `palavras.json` com `preparar.py` sobre a locução;
- mantenha os tipos de cena e reescreva os textos do plano.

Para formato vertical 9:16, as cenas precisam ser reposicionadas.

## Erros que já custaram retrabalho (não repetir)
- Analisar só "os trechos importantes": decupe e audite o vídeo inteiro.
- Olhar uma folha a cada 2 s: zoom, transição e saída de letra acontecem em 0,1 a 0,4 s.
- Trocar mergulho contínuo de câmera por corte: quando uma cena vira a tela da próxima, use `moldura` ou `desktop`.
- Texto que só aparece: a referência quase sempre tem entrada, reacomodação e saída.
- Interface no idioma errado: copie o idioma da referência (menus em alemão, "Intensity", "For you").
- Entregar sem auditoria e sem a revisão do analista.
