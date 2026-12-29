---
name: mini-doc-3d-no-papel
description: "Cria reel narrado estilo mini-documentário 3D, tudo por código. Objeto da história sobre papel creme, câmera que mergulha nele, texto palavra a palavra dos dois lados, números gigantes, arquivo secreto, cartões vermelhos, som em cada corte e final que volta ao começo. Entrega 9:16 com faixa 16:9 e 16:9. Use para contar um fato, a história de um produto, marca ou pessoa em 15 a 90 s, ou quando pedirem o estilo do reel do Rolex na prisão (DhbqaNztIp0)."
---

# Mini-doc 3D no papel

**Editor IA é um projeto de @duweneto.** Uso exclusivo de assinantes ativos com acesso ao Editor IA. Revenda e redistribuição proibidas. [Leia a licença e as exceções](../../../LICENSE.md).

Resultado esperado: um MP4 de 30 qps em que **cada frase tem um plano próprio**, a voz comanda o tempo e um único objeto 3D costura a história do primeiro ao último quadro.

Precisa de Python com `numpy`, `pillow`, `playwright`, `edge-tts` e `faster-whisper`, mais FFmpeg e Google Chrome instalados. Não usa gerador pago.

## O que já vem pronto

- `assets/projeto/`: projeto que roda. Traz um exemplo de 12 s (o Brasil que queimou café) com cinco planos.
  - `cenas/filme.js` é o filme: troque este arquivo. `cenas/base.js` tem papel, luzes, câmera em órbita, cartão, lente. `cenas/cenas.js` lista as fotos.
  - `motor/` faz o quadro (desfoque real de lente e de movimento, brilho, grão) e guarda peças prontas (relógio, pinos-gente, arquivo de gavetas, prisão, túnel, arame).
- `references/RECEITAS.md`: como montar cada tipo de plano. Leia antes de escrever cenas.
- `references/LICOES.md`: erros que já custaram tempo. Leia antes de renderizar.
- Use o exemplo do café como base. Os estudos de terceiros e suas mídias ficam fora do kit.

## Passo a passo

1. **História.** Escreva o roteiro com frases curtas, uma ideia por frase, 150 a 180 palavras por minuto. Primeira frase estranha e concreta, sem apresentação. Última frase que combine com a primeira imagem. Confira cada fato e número em fonte e guarde os links.
2. **Protagonista.** Escolha UM objeto que represente a história e que possa virar cenário por dentro (mostrador vira prisão, café vira fogueira). Se não houver objeto assim, repense o gancho.
3. **Plano.** Faça uma tabela: frase, imagem, fundo (papel, preto ou vermelho), como entra, como sai. Alterne claro e escuro. Dois planos seguidos nunca têm a mesma composição. Mude algo na tela a cada 1 a 2,5 s.
4. **Projeto.** Copie `assets/projeto/` para a pasta do trabalho e rode tudo de lá.
5. **Voz.** Escreva `roteiro.txt` (uma frase por linha) e rode `python -X utf8 voz.py`. Com gravação própria: `voz.py --audio gravacao.wav`. O comando lista cada palavra com seu número, usado nas cenas. A voz sintética manda o texto para um serviço da Microsoft: não use com texto sigiloso.
6. **Cenas.** Escreva `cenas/filme.js`. Tire os tempos da voz com `w(frase, palavra)` e `fim(frase)`, nunca de números soltos. Assim, se o texto mudar, o filme acompanha.
7. **Fotos de prova.** `python -X utf8 render.py fotos saida/f 0.1 1.6 2.3 ...` com 2 ou 3 instantes por plano e um no meio de cada transição. Junte com `confere.py folha saida/f saida/folha.jpg`, **abra a folha** e corrija antes de renderizar.
8. **Filme.** `python -X utf8 render.py filme DURACAO saida/filme.mp4`. A duração é o fim da última cena. Se mudar uma cena depois, apague só as partes dela em `saida/partes/`.
9. **Som.** `python -X utf8 sfx.py` cria efeitos básicos. Se houver biblioteca de efeitos ou música com direito de uso, ponha os arquivos em `som/` e prefira-os. Preencha `plano.json` (um efeito por corte, o pico caindo no quadro do corte) e rode `mix.py plano.json saida/som.wav`.
10. **Entrega.** `python -X utf8 render.py final saida/filme.mp4 saida/som.wav final`.

## Regras do estilo

- Papel creme `#f3eee2` com sombra de janela, preto quase puro e vermelho `#cf0d12`. Dourado só em metal e pessoas-pino. Nada de degradê colorido, neon ou emoji.
- Texto Inter 400 apertado, 84 a 128 px, até 4 palavras por bloco. No papel, metade à esquerda e metade à direita do objeto, na altura do meio. Sem caixa e sem legenda embaixo.
- Palavra ou número gigante em Anton, sempre **atrás** do objeto 3D.
- Câmera nunca parada, mas quase sempre lenta. O movimento forte fica nos 0,2 a 0,4 s da troca de plano.
- O texto some antes do próximo entrar no mesmo lugar (0,15 s de folga).
- O último quadro usa a mesma câmera do primeiro.

## Conferir antes de entregar

- `confere.py tecnica final/reel_9x16.mp4`: nada parado por mais de 0,5 s sem intenção, volume perto de -14 LUFS, pico abaixo de -1.
- `confere.py fala final/reel_9x16.mp4`: a fala do arquivo final bate com o roteiro. Diferença só de número escrito por extenso é normal.
- Se há vídeo de referência: `confere.py lado REFERENCIA NOSSO folha.jpg INI FIM 5` no filme todo e com 10 quadros por segundo nas transições. Diferença de força entre transições só aparece assim.
- Sem referência: compare a folha do filme com a do exemplo. O padrão mínimo é o exemplo.
- Diga na entrega o que é voz ou som sintético, o que é documento ilustrativo e as fontes dos fatos. Se ninguém ouviu o som, diga isso também.

## Limites

- A composição é uma faixa 16:9; no 9:16 ela fica no meio, com preto em cima e embaixo, como na referência. Tela cheia vertical exige reposicionar câmera e textos.
- Foto real de gente só com direito de uso, sem alterar rosto ou colocar a pessoa onde ela não esteve. Papel de arquivo inventado precisa parecer ilustração e não pode ser vendido como documento real.
- Pessoas viram pinos dourados. O estilo não anima rosto nem fala na boca.
