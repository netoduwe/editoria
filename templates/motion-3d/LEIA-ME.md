# Motion 3D · exemplos prontos para copiar

Dois motions 9:16 feitos com Three.js + GSAP e renderizados quadro a quadro (Playwright + FFmpeg). Para um motion novo, **copie a pasta do exemplo mais parecido** e troque copy, cores e tempos. Sempre comece pelo storyboard (skill `diretor-criativo`).

| Pasta | O que é | Técnica | Duração |
|---|---|---|---|
| `01-manifesto-3d/` | Manifesto: um objeto 3D por frase num estúdio com cone de luz e chão espelhado | palavra-chave enorme **atrás** do objeto em profundidade real, lista no mesmo slot, chicote entre estações | 19,6 s |
| `02-interface-viva/` | Uma interface montada ao vivo que vira laje 3D, explode e passa para um teclado que digita o pedido | morph em cadeia (o ponto final do gancho vira a página), câmera passeando, cards que viram, estados de botão, vista explodida, CTA num objeto | 18,8 s |

Cada pasta tem `DIRECAO.md` (roteiro em batidas com tempos) e `index.html` (a composição).

## Preparar (uma vez)
```bash
cd templates/motion-3d
npm install
npx playwright install chromium
pip install numpy scipy        # trilha e SFX sintetizados (opcional)
```
Se tiver o Google Chrome, aponte `CHROME` para ele (renderiza melhor o 3D).

## Renderizar
```bash
node render.mjs <pasta> --sheet 0,1.5,3,6 teste      # folha com a faixa segura (out/teste.jpg) — use a cada mudança
bash finalizar.sh <pasta> <nome-do-arquivo> <segundo-da-capa> [--sfx]
```
O `finalizar.sh` exporta os cues de som, sintetiza trilha + SFX (`audio.py`), renderiza a 90 fps, aplica motion blur de 3 quadros + grão, normaliza para −14 LUFS / −1,5 dBTP e gera a versão com áudio, a sem áudio, a só SFX (com `--sfx`) e a capa. No Windows, rode com o Git Bash.

## Estrutura
- `_base/`: Three.js r181 + addons (bloom, DOF, RoundedBox, Reflector, RoomEnvironment, licença MIT), GSAP e fontes OFL (Inter, Instrument Serif itálico, Anton).
- `render.mjs`: renderer determinístico com os modos `--stills`, `--sheet`, `--cues`, `--audit` e vídeo.
- `audio.py`: trilha (BPM, acordes e drop lidos de `window.MUSIC` da composição) + SFX a partir dos `cue()` da timeline.

## Onde mexer
- **Copy:** textos no HTML (`.fil`/`.cap`/`#k1`…) e palavras-chave 3D em `KW` (ex. 01). Troque `@seu.perfil` pelo @ de `marca/design.md`.
- **Cores e fontes:** variáveis no topo do `index.html`; use as de `marca/design.md`.
- **Tempos:** blocos `===== N ·` dentro de `build()`. O som acompanha porque cada evento chama `cue()`.
- **Trilha:** `window.MUSIC` (bpm, `off` = primeira batida, `build`/`drop`, `prog`).
- **Faixa segura:** `SAFE` (x 110–930, y 470–1430) aparece desenhada em toda `--sheet`.

## Regras
- Cada quadro depende só de `t`: nada de `Math.random`, `Date.now` ou transição CSS.
- Copy só com o que o aluno disse ou deu; nada de número ou promessa inventada.
- Entregue com áudio e sem áudio; mostre a prancha antes do render final.