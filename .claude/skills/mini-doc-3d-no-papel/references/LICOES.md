# Lições (o que deu errado e como evitar)

- **Transição fraca só aparece ao lado da referência.** Folhas com 1 quadro por segundo escondem o problema. Use 5 por segundo no filme todo e 10 nas viradas.
- **Cena anterior vazando.** Luz, objetos e escala são os mesmos em todo o filme. Chame `so({...})` no começo de todo `tres` e redefina qualquer posição que outra cena mexa.
- **Anéis repetidos no movimento rápido.** Falta de subquadros. Suba `mov` para 14 naquele trecho.
- **Luz estourada.** Fogo e lâmpadas somam. Se o objeto perdeu a cor e virou amarelo ou branco, corte a intensidade para um quarto antes de mexer no resto.
- **Texto sobre texto.** Dois blocos no mesmo lugar: `sai` do primeiro precisa ser o início do segundo menos 0,25 s.
- **Texto encostado no objeto ou na borda.** Deixe 50 px livres de cada lado. Diminua a letra antes de afastar o bloco.
- **Número gigante cortado no topo.** Em Anton, a altura visível é cerca de 0,86 do tamanho. Confira no fim do plano, quando a câmera já andou.
- **Desenho sumindo depois de uma foto.** Se usou `translate` para a foto, os traços por cima precisam da mesma origem.
- **Espaço entre letras some.** O Chrome perde `letterSpacing` ao ler depois de `save()`. Guarde o valor antes.
- **Voz atrasada em relação ao texto.** O motor adianta cada palavra 0,09 s de propósito. Não compense de novo.
- **Efeito sonoro fora do corte.** Muitos arquivos começam com silêncio. Alinhe pelo pico.
- **Renderizar tudo de novo.** Desnecessário: apague só as partes da cena alterada.
- **Mudou `roteiro.txt`?** Rode a voz de novo, refaça todas as partes e revise os tempos do `plano.json`, que são fixos.
