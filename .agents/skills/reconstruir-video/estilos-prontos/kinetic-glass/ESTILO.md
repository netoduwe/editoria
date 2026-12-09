---
name: reel-kinetic-glass
description: Cria vídeo 100% motion (sem rosto), 16:9, no estilo "Kinetic Glass": tipografia cinética com desfoque palavra a palavra sincronizada à locução, cartões de vidro fosco sobre onda azul, janela de app digitando o prompt, dock com ícones ampliando, seletor com círculo vermelho, notebook 3D no céu, quadro de cortiça com fio vermelho e celular com comentários no CTA, tudo trocado com chicote de câmera e desfoque de movimento. Use quando pedirem esse estilo, "Kinetic Glass".
---

# Reel Kinetic Glass

Estilo pronto do motor de cenas da skill `reconstruir-video`: o motor é `../../motor-base/` (mesmo `engine.html`), o exemplo é `plano.json` desta pasta e os scripts ficam em `../../scripts/`. Onde este texto diz `motor/`, leia `motor-base/`.

## O estilo
- **Sem apresentador na tela:** só a locução. A cada frase (2 a 4 s) entra uma cena diferente. Nunca repita o mesmo tipo de cena seguido.
- **Câmera contínua (o que mais vende o nível):** as cenas não só cortam, elas se encaixam. A cena vira a tela de um notebook/monitor e a câmera recua revelando o aparelho numa foto real (`moldura` + `recuo`), ou a câmera mergulha na tela e a próxima cena já está lá (`mergulho`). Use 3 a 4 vezes por vídeo.
- **Transições (`entrada`):** `chicote` (padrão: desliza com desfoque forte), `zoom` (vem de perto desfocado), `recua` (abre ampliado e assenta), `giro` (gira em 3D). Nunca repita a mesma duas vezes seguidas. Toda cena tem câmera andando (aproximação + deriva + leve rotação).
- **Texto entrando/saindo:** cada palavra entra deslizando da direita com desfoque → nítido (0,38 s) e as palavras que já estão na tela se reacomodam suavemente para manter a frase centrada. Quando a frase muda (vírgula ou 4 palavras), o bloco anterior sai subindo e desfocando (0,3 s).
- **Fotos reais** de fundo e de aparelhos (`motor/img/`): dunas, nuvens, notebook na mesa, notebook nas nuvens, monitor à noite. Para criar outros: gere uma foto com a tela verde chapada (#00FF00) e rode `python scripts/tela_verde.py foto.png motor/img/nome.png`; ele imprime o `tela` para o plano.
  - Destaques: `risca` (linha laranja corta a palavra: "não é um editor"), `laranja` (palavra em #EE6A3C) e `serif` (Instrument Serif itálico).
- **Paleta:** azul profundo #1A2BC9→#2C46EE com dobras de luz (`onda`), lavanda clara, pôr do sol (`dunas`, `nuvens`), branco, cortiça. Laranja #EE6A3C e vermelho #D9262B só para acento.
- **Vidro:** cartões brancos translúcidos com desfoque de fundo, borda branca fina e sombra azulada, cantos de 34 a 60 px.

## Cenas (`tipo` no plano)
| tipo | uso | parâmetros |
|---|---|---|
| `titulo` | frase solta, gancho | `fundo` (dunas, nuvens, lavanda, onda, branco, escuro, cortica ou `img`), `cor`, `tam`, `peso`, `sombra`, `pequeno` (linha pequena acima), `doc` (título de um papel 3D à direita) |
| `janela` | "eu pedi / digitei" | `saudacao`, `texto`, `cps`, `rodape`, `resposta` {titulo, texto, card} (depois de enviar vira a conversa: Pondering → resposta → card roxo carregando); no fim o cursor clica em enviar e a câmera mergulha |
| `notif` | pergunta, mensagem | `app`, `icone`; o texto é a fala digitada |
| `slider` | "mais forte / mais sutil" | `app`, `rotulo`, `de`, `ate`, `final` (%), `quebra` (frase que desce para a 2ª linha cinza e leva o slider ao `final`) |
| `abas` | escolher entre opções | `itens` [{txt, ic, em}], `estilo` `botao` (bolinha branca; `expande` vira tela branca para a cena seguinte) ou `texto` (pílula amarela, bola de luz acima) |
| `cinetico` | tipografia cinética | `texto` digitado numa barra de vidro; cada letra sai voando com desfoque e monta o título grande acima; `cps`, `digitaEm` |
| `busca` | "como fazer X" | `texto` (busca digitada), `itens` (resultados) |
| `seletor` | escolher uma opção, número | `itens`, `alvo` (índice que ganha o círculo vermelho), `rodape` [esq, dir] |
| `dock` | ferramentas, "sem X, só Y" | `icones` [{l, c, tc, nome, riscar}], `focos` [[índice, momento 0–1]] |
| `laptop` | "tudo que você viu" | `posicoes` [[x,y]] das palavras soltas ao redor |
| `notas` | virada, objeção | `notas` [{frase, texto, x, y, rot, carimbo}]; a câmera viaja de nota em nota quando a frase é dita; `carimbo` vira selo vermelho circulado |
| `desktop` | abertura: papel de parede em tela cheia → recua até o notebook → janela do app abre → mergulho inclinado no prompt seguindo o cursor | `img`, `tela`, `papel`, `tituloAte`, `digitaDe`, `recuaEm`, `janelaEm`, `mergulhaEm`, `zoomFinal`, `inclX/Y/Z`, `menus`, `relogio` |
| `moldura` | ligar cenas com câmera contínua | `img` (PNG com a tela transparente, ex. `img/notebook_mesa.png`), `tela` {x,y,w,h}, `recuo` (abre com a câmera dentro da tela e recua revelando o aparelho; a cena anterior continua passando na tela), `mergulho` (fecha entrando na tela e a próxima cena já está lá dentro) |
| `celular` | CTA de comentário (Instagram modo escuro) | `fala`, `digita` (texto digitado no teclado), `tecladoEm`, `meu` (comentário postado), `comentarios` [{nome, quando, texto, cor, acoes, mais}], `reel` |

Use ícones com letras/emoji próprios. Logos de marcas só com permissão.

## Requisitos
`pip install faster-whisper numpy playwright`, `python -m playwright install chromium`, ffmpeg no PATH e, de preferência, `CHROME` apontando para o Google Chrome.

## Recriar uma referência: trava de cobertura total (obrigatória)
Ninguém escolhe "os trechos importantes": o script divide o vídeo inteiro e a auditoria confere o vídeo inteiro.
1. **Decupar tudo:** `python scripts/decupar.py ref.mp4 JOB/decupagem` divide a referência em planos de no máximo 2 s (cortando também nas trocas de cena) e gera uma folha densa por plano (`planos/pNN.jpg`, 1 quadro a cada 4, com número do quadro e segundo), além de `fichas.json` com uma ficha vazia por plano e `INDICE.md`.
2. **Fichas:** quem tem visão multimodal preenche **todas** as fichas (formato em `DECUPAGEM.md`) olhando cada folha, e marca `"feito": true`. Sem 100% das fichas feitas, não se começa a recriação.
3. **Recriar:** o editor transforma ficha por ficha em cena do `plano.json`. Efeito sem tipo de cena → cria-se o tipo no motor.
4. **Auditar tudo:** `python scripts/auditar.py ref.mp4 JOB/final.mp4 JOB/auditoria` compara as duas a cada 0,5 s (cor, estrutura, movimento de câmera) e gera `RELATORIO.md` com ✓/❌ por janela e uma folha (referência em cima, recriação embaixo) para cada trecho reprovado.
5. **Corrigir e repetir:** cada ❌ vira correção, ou uma justificativa escrita (ex.: asset que não dá para copiar). Repita 3–4 até não sobrar ❌ sem explicação.
6. **Revisão:** o agente multimodal assiste ao lado a lado e só então vai para o aluno, junto com o `RELATORIO.md`.

## Decupagem
Antes de recriar uma referência, preencha `DECUPAGEM.md` (uma ficha por plano, com segundos exatos de câmera, texto e transição). Quem tem visão multimodal faz a ficha; o editor transforma em `plano.json`.

## Passo a passo (cada job na sua pasta)
1. **Locução.** Grave ou gere a narração (só voz, 30 a 45 s). Rode `python scripts/cortar.py LOCUCAO JOB --transcrever` para ver as frases e depois `--trechos "ini-fim,..."`. Saem `voz.mp4` e `palavras.json`.
2. **Plano.** Copie `exemplos/plano.json` para o JOB. Uma cena por frase: `frase` é o começo dela copiado de `palavras.json`. Monte o arco: gancho (`titulo` em `dunas`) → negação com `risca` → prova (`janela`, `notif`, `slider`, `busca`) → benefícios (`seletor`, `titulo` onda) → "sem X, só Y" (`dock`) → recapitulação (`laptop`) → objeção (`notas`) → CTA (`celular`).
3. **Montar.** `python scripts/montar_spec.py JOB` imprime as cenas com tempos e palavras.
4. **Quadros.** `python motor/render.py JOB/spec.json JOB/x.mp4 --stills 2,8,15` e confira se o texto cabe e nada sai da tela.
5. **Render.** `python motor/render.py JOB/spec.json JOB/final.mp4 --audio JOB/voz.mp4`. Trilha opcional por baixo, bem baixa (a referência tem só voz e cliques).
6. **Avaliar sempre (obrigatório).** Gere o lado a lado com a referência e avalie em câmera lenta (6 quadros/s) as transições, a entrada/saída das letras e os zooms antes de entregar. Se a referência tem um efeito que o seu não tem, não está pronto.

## Ajustes
- Cores e cenas ficam em `motor/engine.html` (objeto `C`, uma entrada por tipo; crie novos tipos ali).
- O tempo é só `window.__T`/`renderAt(t)`; nada de `requestAnimationFrame`.
- Formato 1920×1080. Para 9:16 é preciso reposicionar as cenas (não incluso).
- Fontes Inter e Instrument Serif (OFL) em `motor/fonts/`.
