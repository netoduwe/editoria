# Roteiro e voz

## Estrutura que o modelo usa (AIDA)

| Parte | Tempo | Cenas do modelo |
|---|---|---|
| Atenção: o problema acontecendo, na primeira frase | 0 a 6 s | `meia`, `pergunta` |
| Interesse: o que a pessoa sente e já tentou | 6 a 19 s | `medo`, `levanta`, `peso`, `recaida` |
| Desejo: como fica com o produto | 19 a 35 s | `sequencia`, `marca`, `rotina`, `cama`, `cadeira`, `tapete`, `volta` |
| Ação: prova, garantia e um único pedido | 35 s até o fim | `convite`, `acao` |

A primeira frase é uma cena de verdade, não uma apresentação. Frases curtas, jeito de falar, uma ideia por linha.

## Itens do `roteiro` no projeto.json

- `id`: nome da cena, igual ao da função no `cenas.py`.
- `texto`: exatamente o que é dito no áudio, na ordem do áudio.
- `"passagem": true`: troca de lugar no começo da cena, com uma cortina desfocada que cruza bem na frente da câmera.
- `"respiro": 0.4`: silêncio extra, em segundos, no fim da cena.
- `"fora": true`: a frase existe no áudio, mas fica fora do vídeo. O corte é automático.
- `"so_com_depoimentos": true`: a frase só entra se houver `depoimentos.json`.

`cauda` é o tempo de sobra depois da última palavra.

## Narração

- Um arquivo só, com todas as frases na ordem, em `narracao` (ogg, mp3 ou wav). Sem música no fundo.
- Voz gravada por uma pessoa ou gerada por qualquer ferramenta. Confira se a licença da ferramenta permite anúncio pago.
- Não precisa marcar tempo: o programa ouve o áudio e acha cada palavra. Outro idioma: mude `idioma` (`en`, `es`).
- Escreva número do jeito que é falado: "sete dias", não "7 dias".
- Trocou o áudio ou o texto, rode `prova` de novo. O alinhamento se refaz sozinho.

## Música e efeitos

A trilha é composta pelo programa: começa contida e abre na cena indicada em `trilha.virada`. `bpm` muda a velocidade, `volume` e `efeitos` vão de 0 a 2. Para usar outra música, coloque o arquivo na pasta e aponte `trilha.arquivo`. Só use música com licença para anúncio.
