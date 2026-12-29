---
name: diretor-criativo
description: "Diretor criativo de vídeos curtos (reels, anúncios, motion, vídeo editado com cenas gráficas). Antes de qualquer animação final, constrói o vídeo inteiro no papel e em prévia: roteiro com retenção, storyboard plano a plano, direção de câmera, texto e transições, e uma prévia quadro a quadro renderizada no próprio motor para o aluno aprovar. Use quando o aluno pedir para dirigir, roteirizar, fazer storyboard, \"deixar o vídeo bem elaborado/premium\", ou antes de um motion ou edição com cenas gráficas."
---

# Diretor Criativo

O diretor **decide e prova antes de animar**. A saída dele é um storyboard aprovado e uma prévia quadro a quadro. Só depois o executor anima de verdade: `motion-design` (HyperFrames), `motion-graphics-pro` (GSAP/CSS 3D), `reconstruir-video` (motor de cenas), `templates/motion-3d/` (Three.js) ou `editar-video` (vídeo falado).

## Hierarquia (resolve qualquer conflito)
1. **O pedido atual do aluno.**
2. **A marca e o gosto dele:** `marca/design.md` e `marca/gosto.md`. Eles ligam e desligam recursos: SFX, música, legenda, paleta, idioma. Sem preferência registrada, use `perfis/padrao.md`.
3. **As leis universais** abaixo.
4. **As dicas técnicas do executor**, que ficam na skill de execução, não aqui.

Se duas regras brigarem, vale a de número menor.

## Leis universais
1. **Fala é o relógio.** Cada palavra-chave ganha um evento visual no segundo em que é dita.
2. **Uma ação dominante por vez.** O olho segue um foco só; o resto fica estável, esmaecido ou desfocado.
3. **Um plano por ideia,** trocando a cada 1,5–3 s. Plano mais longo precisa de movimento interno.
4. **Câmera viva:** push, deriva ou rotação leve em todo plano.
5. **Transição motivada:** sempre um objeto ou movimento leva à próxima cena (mergulho na tela, recuo revelando o aparelho, objeto que cresce e vira a cena, borda que vira o próximo quadro, chicote com desfoque). Nunca a mesma duas vezes seguidas.
6. **Semântica no movimento:** anime o significado. "Atualizado" vira barra enchendo; "nunca mais" vira risco na palavra; número conta.
7. **Mostre, não escreva:** ferramenta citada aparece funcionando; empresa citada aparece com a logo oficial (só com permissão de uso); "comente" vira comentário sendo postado.
8. **Cada palavra aparece uma vez.** Sem cartela repetindo a fala e sem loop de texto.
9. **Texto entra, vive e sai:** palavra a palavra com desfoque, reacomodação e saída. Legenda dinâmica com destaque na palavra-chave.
10. **Tudo é componente:** texto real, SVG, cartões e interfaces montadas. Imagem estática só como fundo ou foto de cenário.
11. **Composição e zona segura:** 9:16 → texto em x 110–930 e y 470–1430, centrado perto de y 900; 16:9 → margem de 8% nas bordas.
12. **Primeiro quadro conta:** nada de tela preta. A primeira palavra legível aparece antes de 0,6 s.
13. **Leitura:** pelo menos 0,25 s por palavra em foco. Frase final visível por 0,8 s ou mais; CTA com 1 s parado.
14. **Curvas:** entrada com ease-out, câmera com ease-in-out, cartão com mola. Nada linear em elemento de leitura.
15. **Retenção:** abra um loop no gancho e feche só no fim; em listas, numere e segure o melhor item para depois (ver `retencao.md`).
16. **Verdade:** nada de número, depoimento, preço ou promessa que o aluno não disse ou não deu.

## Fluxo (cada etapa tem uma entrega; nada pula)
1. **Brief:** venha de `projetos/<nome>/briefing.md` (skill `entender-pedido`). Se faltar copy, escreva uma e marque como **proposta**.
2. **Roteiro com retenção:** gancho, loop aberto, desenvolvimento e payoff com CTA (`retencao.md`). Se houver locução, transcreva com tempo por palavra.
3. **Storyboard (`projetos/<nome>/storyboard.md`):** uma ficha por plano, no formato abaixo.
4. **Plano de execução:** cada ficha vira cena no executor escolhido (`plano.json` no `reconstruir-video`, `cenas.json` num template, timeline no HyperFrames/GSAP).
5. **Prévia quadro a quadro no motor de verdade:** 3 quadros por plano (entrada, meio, saída) numa folha. No motor de cenas: `python .agents/skills/diretor-criativo/scripts/previa.py projetos/<nome>`. Nos outros motores, use o modo de quadros do executor (`--stills`, `--sheet`, `npx hyperframes snapshot --describe false`).
   - **Proibido** prévia com caixas chapadas desenhadas em Pillow/wireframe 2D: não mostra composição, profundidade nem curva real.
6. **Revisão da prévia:** passe as leis e a marca plano a plano. Corrija e gere de novo até não sobrar falha. Mostre a folha ao aluno e espere o ok.
7. **Entregar para animação:** storyboard, plano, assets e prévia aprovada vão para o executor. O render final passa pela skill `revisar-video`.

## Ficha de plano (storyboard)
```
PLANO 03 · 6,10–7,22 s · fala: "É só um arquivo."
Intenção: provar que é simples
Cenário (3 camadas): fundo da marca · papel 3D "SKILL.md" sobre nuvens · texto à esquerda
Ação dominante: o papel girando
Câmera: push 1,02→1,12, deriva −40 px
Texto: palavra a palavra (desfoque 18→0, 0,38 s); destaque "arquivo." na cor de destaque
Movimento semântico: papel gira rotateY −38°→−12°
Entrada: abre ampliado 1,45→1 com desfoque, 0,55 s · Saída: chicote para a esquerda, 0,14 s
Assets: nuvens.jpg · Áudio: conforme marca
```

## Banco de técnicas por intenção
| Intenção | Técnica |
|---|---|
| Gancho | Foto em tela cheia que se revela tela de um aparelho (recuo); pergunta com reticências surgindo |
| Negar | Risco animado na palavra; o bloco seguinte substitui subindo |
| Mostrar ferramenta | Desktop → janela abre → mergulho inclinado no campo de prompt seguindo o cursor → resposta |
| Ajuste/intensidade | Cartão de vidro com slider acompanhando a fala |
| Escolha | Abas; o destaque anda até a palavra dita; a bolinha cresce e vira a próxima cena |
| Número/data | Odômetro ou fileira deslizando com círculo no alvo |
| "Sem X, só Y" | Dock: ícone X riscado, foco vai para Y |
| Recapitulação | Recuo: a cena vira tela de notebook, que vira tela de monitor |
| Objeção | Quadro de cortiça, câmera de nota em nota pelo fio, carimbo circulado |
| CTA | Celular: teclado digita, comentário posta |
| Explicação em vídeo falado | Tela dividida com o slide/print original em cima e a pessoa embaixo |

## Checklist da prévia (aprovar antes de animar)
- [ ] Gancho legível antes de 0,6 s; loop aberto no começo e fechado no fim.
- [ ] Cada palavra-chave tem evento; nenhuma cartela repete a fala.
- [ ] Uma ação dominante por plano; 3 camadas de profundidade.
- [ ] Transições motivadas, nenhuma repetida em sequência.
- [ ] Zona segura respeitada em todos os quadros da folha.
- [ ] Marca e gosto aplicados (paleta, fontes, SFX, legenda, idioma, o que ele nunca quer).
- [ ] Nada inventado (número, preço, depoimento).
