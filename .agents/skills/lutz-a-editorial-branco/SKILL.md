---
name: lutz-a-editorial-branco
description: "Edite Reels falados e cortes de podcast no estilo Lutz A, Editorial Branco ou Lutz Branco. Use para o visual de papel branco com título preto, traço à mão, enumeração progressiva e ilustrações que explicam a fala. Preserva o cenário e centraliza o rosto."
---

# Lutz A · Editorial Branco

**Editor IA é um projeto de @duweneto.** Uso exclusivo de assinantes ativos com acesso ao Editor IA. Revenda e redistribuição proibidas. [Leia a licença e as exceções](../../../LICENSE.md).

Entregue um Reel vertical de fala com uma ideia completa. Centralize o apresentador. Esta receita é para conteúdo orgânico. Preserve a identidade da marca do novo vídeo. Não estenda automaticamente o preto e branco a anúncios.

## Direção do estilo

Use o branco para organizar o raciocínio. A cada bloco, o olhar precisa saber para onde ir.

- **Abertura.** Preserve a câmera nos 1.010 px superiores. A pergunta já está visível no primeiro quadro. Um numeral real, em Anton, ganha um círculo imperfeito em dois traços. À direita, uma linha leve em Bebas Neue e outra pesada em Anton. Sem quantidade na fala, centralize a frase e sublinhe a palavra forte.
- **Enumeração.** Ao abrir a lista, recue o plano até cerca de 870 px. Revele uma linha por vez, com numeração à esquerda e complemento à direita. O círculo acompanha o item ativo em 180 ms. Escureça o ponto atual e retenha os anteriores em cinza. Se não houver enumeração, omita a lista.
- **Desenvolvimento.** Alterne aproximações em cima com ilustrações sobre branco abaixo. Deixe a ilustração explicar o exemplo. Para uma comparação, mostre os dois objetos em sequência. Para uma conclusão, recolha o desenho e dê mais espaço à fala.
- **Acabamento.** Fundo #FFFFFF, tinta #000000, apoio #535353. Filetes em baixa opacidade apenas no rodapé. Confira se a arte tem contraste contra o branco e se o traço não corta acentos.

## Aplicação a uma nova gravação

1. **Contexto.** Leia a identidade e as decisões da marca em `marca/` ou `marcas/<nome>/`. Prepare o briefing em `projetos/<nome>/` com `entender-pedido`.
2. **Montagem.** Transcreva com tempos por palavra. Escolha uma abertura forte já dita. Corte repetições e desvios mantendo a explicação, um exemplo útil e a última frase inteira. Deixe a duração seguir a ideia. Não acelere para caber em 30 s. Se pedirem as três versões, use a mesma montagem, voz e pausas.
3. **Rosto.** Mantenha o cenário físico. Centralize a cabeça inteira, incluindo cabelo e fones. Não use máscara de silhueta. Suavize a câmera dentro de cada plano e reinicie o eixo a cada corte. Não siga o interlocutor errado. Se a fonte já tiver textos impressos, procure a limpa ou retire só as bordas que preservem a pessoa.
4. **Prancha.** Use o modo `proof` do próximo passo. Verifique a abertura, cada mudança e o final antes de aprovar o render.
5. **Composição.** Leia [Aplicação e teste](references/aplicar.md). Copie [o plano de exemplo](references/exemplo.json) para o job e substitua a fala, os tempos, a câmera e as cenas. O [modelo executável](scripts/lutz.cjs) recebe a montagem limpa com voz. Teste, inspecione a prova e exporte em 1080 × 1920 a 30 fps. Não modifique a skill instalada.
6. **Revisão.** Ouça a peça inteira, retranscreva o MP4 e confira os dois lados de cada emenda. Verifique rosto, sincronismo, bordas, quebras, acentos e legibilidade no celular. Compare com a V4 e a referência aprovada da marca. Avalie gancho, direção, acabamento, ritmo, marca e fechamento de 1 a 5 em `revisoes.md`. Corrija pontuações abaixo de 4.
7. **Entrega.** Siga a pasta da marca, confira o arquivo salvo, anexe a prova e registre o resultado. Informe limitações reais da fonte e qualquer texto sem apoio na fala. A skill não autoriza publicação, agendamento ou envio externo.

## Regras de leitura

Use uma ou duas linhas e uma palavra dominante por vez. O título e as enumerações já cumprem a função de legenda. Evite duplicações, selos, pílulas, flashes, efeitos sonoros de transição e chamadas inventadas. A tipografia acompanha a fala até o último fonema.
