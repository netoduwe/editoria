---
name: engenharia-reversa-de-video
description: "Medir uma referência e comparar a linguagem visual e a montagem de uma nova peça."
---

# Engenharia reversa de vídeo

**Editor IA é um projeto de @duweneto.** Uso exclusivo de assinantes ativos com acesso ao Editor IA. Revenda e redistribuição proibidas. [Leia a licença e as exceções](../../../LICENSE.md).

Na raiz execute `node scripts/analisar-referencia.mjs referencias/ref.mp4 --saida projetos/estudo/analise`. Separe o que foi medido do que inferiu. Em cada plano registre tempos, posição em frações do quadro, escala das letras, cores, movimento de câmera e relação dos cortes com fala ou som.
Com `copiar-estilo` redija uma receita aplicável a outra história. Teste um plano antes de produzir a peça toda. Para uma comparação use `node scripts/lado-a-lado.mjs referencias/ref.mp4 projetos/estudo/teste.mp4 "0.5:0.5,2:2,4:4" projetos/estudo/prova.jpg`. Ajuste os pares aos eventos equivalentes. Examine também os quadros intermediários e relate as diferenças, sem reutilizar conteúdo do criador.
