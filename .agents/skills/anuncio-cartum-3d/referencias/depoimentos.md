# Depoimentos reais

Só entre com vídeo de gente que autorizou uso em anúncio. Não crie depoimento com personagem nem com IA.

Coloque os vídeos na pasta do projeto e crie `depoimentos.json`:

```json
[
  { "arquivo": "ana.mp4", "de": 12.4, "ate": 15.1, "nome": "Ana",
    "frase": "Eu voltei a caminhar sem medo.", "corte": [160, 0, 607], "zoom": 1.0 }
]
```

- `de` e `ate`: trecho em segundos. Dois a três segundos por fala. Corte em pausa, sem comer sílaba.
- `frase`: o que é dito no trecho, palavra por palavra. Vira legenda.
- `corte`: `[x, y, largura]` em pixels do vídeo original. A altura é calculada para ficar em pé (9 por 16) e tem de caber no vídeo.
- `zoom`: 1.0 parado; 1.14 aproxima. Mude entre duas falas da mesma pessoa.

Vídeo que já tem legenda queimada: escolha um corte acima dela. O som do depoimento entra nivelado com a narração e a música abaixa sozinha.

Não junte pedaços de frases para mudar o sentido. Com o arquivo presente, entra também a frase marcada com `so_com_depoimentos`.
