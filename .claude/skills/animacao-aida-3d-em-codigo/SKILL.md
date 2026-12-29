---
name: animacao-aida-3d-em-codigo
description: "Dirigir um anúncio em quatro etapas com ações de personagem, prova e chamada."
---

# Animação AIDA 3D em código

**Editor IA é um projeto de @duweneto.** Uso exclusivo de assinantes ativos com acesso ao Editor IA. Revenda e redistribuição proibidas. [Leia a licença e as exceções](../../../LICENSE.md).

Escreva uma linha por ação em `projetos/<nome>/aida.md` com tempo, fala, pose inicial e final, olhar, câmera e evidência. Comece pela narração. Para 45 s, experimente estes intervalos e ajuste à dicção.

| Tempo | Função | Plano que resolve a frase |
|---|---|---|
| 0–4 s | Atenção | Mostre o problema em movimento. Pare no gesto que o público reconhece e aproxime o rosto. |
| 4–15 s | Interesse | Experimente uma solução incompleta. Mostre o motivo da falha com um objeto. |
| 15–36 s | Desejo | Demonstre o produto em uso. Mostre o resultado possível e insira prova autorizada antes da oferta. |
| 36–45 s | Ação | Dê uma instrução única e segure a marca e o CTA pelo tempo de leitura. |

Use `anuncio-cartum-3d` para desenho em Blender ou `anuncio-animado-3d` para boneco em Three.js. Dentro da pasta do motor escolhido, execute `python cartum.py nova <destino>` ou `python aida.py nova <destino>`. Use caminho absoluto novo dentro do projeto. Substitua o exemplo inteiro, inclusive preço, garantia e voz. Em `projeto.json` confira a cauda de áudio e o nome da marca. Adapte `cenas.py` ou `cenas.js` na cópia. Use `referencias/depoimentos.md` do motor para as provas.
Gere `prova`, depois `rascunho` e só então `final` com o mesmo comando e destino. Confira se a ação é compreensível no mudo, se mãos e objetos não cobrem o rosto e se a promessa tem suporte. Esta edição usa os motores do kit e dispensa o modelo externo de campanha.
