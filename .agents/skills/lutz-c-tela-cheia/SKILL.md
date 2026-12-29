---
name: lutz-c-tela-cheia
description: "Edite Reels falados e cortes de podcast em Lutz C, Tela Cheia ou Lutz Tela Cheia. Use quando a pessoa e o cenário ocupam o quadro inteiro, com legendas fluidas, sublinhado desenhado, aproximação sutil e sem painel ou ilustrações."
---

# Lutz C · Tela Cheia

**Editor IA é um projeto de @duweneto.** Uso exclusivo de assinantes ativos com acesso ao Editor IA. Revenda e redistribuição proibidas. [Leia a licença e as exceções](../../../LICENSE.md).

Entregue um Reel vertical de fala com uma ideia completa. Centralize o apresentador. Esta receita é para conteúdo orgânico. Preserve a identidade da marca do novo vídeo. Não estenda automaticamente o preto e branco a anúncios.

## Aplicação a uma nova gravação

1. **Contexto.** Leia a identidade e as decisões da marca em `marca/` ou `marcas/<nome>/`. Prepare o briefing em `projetos/<nome>/` com `entender-pedido`.
2. **Montagem.** Transcreva com tempos por palavra. Escolha uma abertura forte já dita. Corte repetições e desvios mantendo a explicação, um exemplo útil e a última frase inteira. Dê contexto suficiente para quem não viu o episódio e um desfecho natural, fiel à fala, porque um corte curto demais soa estranho e incompleto. Deixe a duração seguir a ideia. Não acelere para caber em 30 s. Se pedirem as três versões, use a mesma montagem, voz e pausas.
3. **Palavras ambíguas.** Antes de compor, confira no áudio original toda palavra curta ou pouco clara, sobretudo negações, porque um "não" perdido inverte a frase. Corrija a legenda ou retire a passagem ambígua da voz e do texto sem mudar o sentido. Não basta omitir a palavra só da legenda. Se o sentido não se preservar, escolha outro trecho.
4. **Rosto.** Mantenha o cenário físico. Centralize a cabeça inteira, incluindo cabelo e fones. Não use máscara de silhueta. Suavize a câmera dentro de cada plano e reinicie o eixo a cada corte. Não siga o interlocutor errado. Se a fonte já tiver textos impressos, procure a limpa ou retire só as bordas que preservem a pessoa.
5. **Prancha.** Planeje uma ação visual por frase em `prancha.json`. Quando a fala citar um número, como calorias, preveja na tela um texto discreto que o apresente como exemplo específico, porque o valor varia e não deve parecer regra geral. Use o modo `proof` do modelo antes de renderizar. Confira o gancho, as palavras importantes e o fechamento. Só pule a pedido explícito e registre a exceção.
6. **Composição.** Leia [Aplicação e teste](references/aplicar.md). Copie [o plano de exemplo](references/exemplo.json) para o job e substitua a fala, os tempos, a câmera e as cenas. O [modelo executável](scripts/lutz.cjs) recebe a montagem limpa com voz. Teste, inspecione a prova e exporte em 1080 × 1920 a 30 fps. Não modifique a skill instalada.
7. **Revisão.** Ouça a peça inteira, retranscreva o MP4 e confira os dois lados de cada emenda. Verifique rosto, sincronismo, bordas, quebras, acentos e legibilidade no celular. Compare com a V4 e a referência aprovada da marca. Avalie gancho, direção, acabamento, ritmo, marca e fechamento de 1 a 5 em `revisoes.md`. Corrija pontuações abaixo de 4.
8. **Entrega.** Siga a pasta da marca, confira o arquivo salvo, anexe a prova e registre o resultado. Deixe os números citados na fala fora da legenda de postagem, porque ali perdem o contexto da tela. Informe limitações reais da fonte e qualquer texto sem apoio na fala. A skill não autoriza publicação, agendamento ou envio externo.

## Direção do estilo

Deixe o rosto conduzir o vídeo. O movimento vem dos planos e da leitura, com a fluidez tipográfica da versão preta.

- **Abertura.** A câmera ocupa todo o 9:16. Componha duas linhas brancas em inclinação suave, com pergunta leve em Bebas Neue e núcleo em Anton. Sublinhe a palavra de impacto com um traço de 540 ms. Gancho legível no primeiro quadro.
- **Enquadramento.** Ajuste a posição a cada plano. Aproxime devagar durante 2,9 s e varie a escala no corte. Preserve o olhar, queixo, testa e microfone. Se a fonte for horizontal e faltar altura, prolongue apenas a base escura abaixo da área de leitura. Evite repetir o rosto ou as mãos.
- **Texto.** Apoie a legenda num degradê discreto, com sombra preta e contorno. Faça o bloco subir 13 px e crescer de 96,9% a 100% em 219 ms. Saída em 140 ms. A palavra acende no tempo da sílaba, sem saltos bruscos. Em enumerações, troque o termo principal mantendo o complemento no mesmo eixo.
- **Acabamento.** Texto #FFFFFF, apoio #D5D5D5. Preserve a cor da filmagem. Sem painel inferior, ícones, moldura, desenhos ou extração do apresentador. Revise em especial se a legenda chega perto da boca e se a sombra sustenta a leitura em roupas claras.

## Regras de leitura

Use uma ou duas linhas e uma palavra dominante por vez. O título e as enumerações já cumprem a função de legenda. Evite duplicações, selos, pílulas, flashes, efeitos sonoros de transição e chamadas inventadas. A tipografia acompanha a fala até o último fonema.
