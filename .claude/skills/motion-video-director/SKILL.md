---
name: motion-video-director
description: "Planeja, dirige e produz vídeos com motion 2D/3D em código (Canvas, SVG, Three.js, GSAP, Motion Canvas), hooks, explainers e talking-head com legenda e voz. Use quando o vídeo precisa de direção criativa completa, com motion sincronizado à música, desfoque de movimento e render."
---

# Motion Video Director

**Editor IA é um projeto de @duweneto.** Uso exclusivo de assinantes ativos com acesso ao Editor IA. Revenda e redistribuição proibidas. [Leia a licença e as exceções](../../../LICENSE.md).

## Procedimento

1. Confirme as entradas antes de codar: nome do produto, promessa em uma frase, 3 a 5 momentos de UI, uma cor de destaque, 10 a 20 clipes reais que o usuário possui e uma faixa livre de royalties com drop claro. Peça o que faltar.
2. Monte o storyboard com todos os tempos alinhados à grade de batidas e mostre-o ao usuário antes de escrever código. Cada compasso tem uma ideia só.
3. Confirme que o Python do projeto roda (`python --version`) antes de qualquer análise. O Python do runtime do agente pode apontar para um caminho inexistente; nesse caso use o Python instalado no projeto e instale numpy e playwright nele.
4. Meça a faixa com numpy antes de escrever o HTML: tempo, grade de batidas, energia por compasso e posição do drop. Calibre a grade às batidas reais do kick, pois o BPM anunciado pela fonte pode não bater com a faixa e desloca todos os cortes. Cada corte cai numa batida forte e cada acerto de UI numa batida.
5. Extraia os clipes com ffmpeg em sequências JPEG a 30 fps, já com crop para a proporção final (ex.: `scale=...:force_original_aspect_ratio=increase,crop=...`). Troque a fonte da imagem por quadro e espere a decodificação antes de capturar, senão o quadro sai com a imagem anterior.
6. Gere subquadros com Playwright: 3 por quadro de saída, em t-1/240 s, t e t+1/240 s, a 180 fps. Junte com ffmpeg: `tmix=frames=3`, depois `select='eq(mod(n\,3)\,2)'` e `setpts=N/60/TB` para sair a 60 fps. A média dos subquadros dá desfoque de movimento real; blur de CSS não substitui isso.
7. Fontes: se a CSS de fontes do Google voltar sem arquivos `woff2`, baixe os arquivos direto do CDN (ex.: fontsource) e referencie-os localmente.
8. Áudio: normalize para -14 LUFS com `loudnorm`. Não adicione efeitos sonoros sem pedido do usuário, porque efeitos genéricos costumam ser rejeitados e competem com a música.
9. Antes do render final, faça uma prova de cerca de 20 quadros em folha única (ffmpeg `tile`). Corrija o que ficar poluído, sobreposto ou ilegível e refaça a prova só dos quadros alterados. Telas pequenas deixam o texto digitado miúdo: amplie a região da UI ou troque por uma tela maior.
10. Faça o render final e monte o MP4 na pasta de saída do job.

## Regras de conteúdo

- Todo número ou afirmação na tela deve vir de uma fonte lida agora. Se não puder confirmar, remova; número sem fonte gera erro publicável.
- Confirme se itens citados (bônus, módulos, preços) ainda fazem parte da oferta. Prints antigos podem estar desatualizados.
- Evite tela preta vazia entre cenas: a cena nova aparece dentro da máscara desde o primeiro quadro.
- Respeite as regras de texto do briefing (ex.: sem ponto final em texto na tela).

## Entrega e checagem

- MP4 no formato pedido (padrão 1920x1080), 60 fps, áudio a -14 LUFS, salvo na pasta de saída do job.
- Confira duração, resolução, fps e volume com ffprobe, e confira ao menos 6 quadros do MP4 final.
- Relate o status real: o que foi conferido e o que não foi. Encaixe de áudio medido não é encaixe ouvido; diga se o vídeo inteiro não foi assistido com som.
- Mantenha o projeto, a mídia original e a entrega. Separe os temporários para revisão.
