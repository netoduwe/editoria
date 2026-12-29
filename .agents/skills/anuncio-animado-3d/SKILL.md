---
name: anuncio-animado-3d
description: "Cria anúncio vertical (1080x1920) com personagem 3D estilo brinquedo, cenários, narração, legenda palavra a palavra, música e efeitos, tudo desenhado por código no computador, sem Blender e sem gerador de vídeo pago. Vem com um anúncio AIDA de 45 s pronto para trocar roteiro, voz, marca, cores e personagem. Use para criar anúncio animado, fazer variações dele ou adaptar para outro produto."
---

# Anúncio Animado 3D

**Editor IA é um projeto de @duweneto.** Uso exclusivo de assinantes ativos com acesso ao Editor IA. Revenda e redistribuição proibidas. [Leia a licença e as exceções](../../../LICENSE.md).

Veja as [exceções da licença](LICENCA.md) e os [componentes de terceiros](TERCEIROS.md).

**Resultado:** `final.mp4` em 1080x1920, 30 quadros por segundo, com fala, música e efeitos mixados em -16 LUFS (volume padrão de rede social). A animação se prende às palavras da narração: trocou a voz, os gestos se ajustam.

## Antes da primeira vez

1. Precisa de Python 3.10 ou mais novo, FFmpeg e Google Chrome.
2. `pip install -r requirements.txt`
3. `python aida.py verificar` (roda na pasta desta skill). Tem de listar tudo com "ok" e mostrar a placa de vídeo.

Sem Chrome: `python -m playwright install chromium`. Sem placa de vídeo funciona, só que bem mais devagar. Na primeira vez, o modelo de transcrição é baixado (cerca de 500 MB); depois tudo roda sem internet.

## Passo a passo

1. **Briefing.** Descubra produto, público, dor, promessa que pode ser provada, garantia e chamada. Peça logo e cores oficiais. Nunca invente logo, número, depoimento, preço ou prazo.
2. **Projeto.** `python aida.py nova <pasta>` copia o modelo. Trabalhe sempre na cópia, fora da pasta da skill.
3. **Roteiro e voz.** Edite `roteiro` no `projeto.json` e grave ou gere a narração desse texto. Leia [referencias/roteiro-e-voz.md](referencias/roteiro-e-voz.md).
4. **Marca e personagem.** Cores, logo, garantia, pele, cabelo e roupa ficam no `projeto.json`. Leia [referencias/visual.md](referencias/visual.md).
5. **Cenas.** Mudou só a voz ou poucas palavras: o `cenas.js` do modelo serve. Mudou o assunto: reescreva as cenas para mostrar o que a frase diz. Leia [referencias/cenas.md](referencias/cenas.md).
6. **Prova.** `python aida.py prova <pasta>` gera `prova.jpg`, uma folha com quadros de cada cena. Olhe a imagem, corrija e repita. Só uma cena: `--cena meia --por-cena 6`. Instantes: `--t 1.2,3.5`.
7. **Rascunho.** `python aida.py rascunho <pasta>` faz um vídeo pequeno para avaliar ritmo e som. Mostre para a pessoa antes do final.
8. **Final.** `python aida.py final <pasta>` renderiza e confere tamanho, duração, volume e fala. Se cair no meio, rode de novo: ele continua de onde parou.

Depoimentos reais em vídeo são opcionais e entram antes da chamada: [referencias/depoimentos.md](referencias/depoimentos.md).

## O que faz ficar bom

- Uma ideia visual por frase. Se dá para entender a cena sem som, está certa.
- Gesto começa junto da palavra ou um pouco antes, nunca depois.
- Pose é parada entre gestos. Personagem que não para de balançar parece robô.
- Pés plantados. Para andar, use `passo` e mude `peE` e `peD` um de cada vez.
- Nada importante abaixo de 1500 px (botões do aplicativo) nem acima de 200 px. A legenda fica em 1392 px.
- Poucos efeitos e baixos. Um som por acontecimento.
- Nada de texto na cena repetindo a legenda.

## Conferir antes de entregar

- `prova.jpg` do final: rosto visível, objeto dentro do quadro, letreiro sem corte, logo certa.
- Nenhuma linha "Palavras que as cenas esperam" sem explicação: ela mostra gestos que perderam a palavra.
- "Conferencia: OK" no fim do comando `final`.
- Tudo o que o vídeo promete está no produto. Saúde, dinheiro e resultado pedem cuidado extra com promessa.
- Diga que a voz foi feita por IA quando for o caso e quando a rede ou a lei pedir.
- Ouça o vídeo inteiro uma vez, ou peça para a pessoa ouvir. Número de volume não garante gosto.

## Se der problema

| Sinal | O que fazer |
|---|---|
| "Só X% das palavras do roteiro aparecem" | O texto do `projeto.json` está diferente do áudio. Corrija o texto. |
| Falta de memória ou travamento | `--paginas 1` no comando `final` |
| Render muito lento | `verificar` deve mostrar a placa de vídeo, não "SwiftShader" |
| `cenas.js nao tem a cena "x"` | O `id` do roteiro precisa ter uma função com o mesmo nome |
| Tela preta ou erro na prova | Erro de escrita no `cenas.js`; a mensagem traz a linha |
