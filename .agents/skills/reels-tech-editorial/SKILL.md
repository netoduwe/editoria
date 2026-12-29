---
name: reels-tech-editorial
description: "Montar uma demonstração de ferramenta com apresentador, interface legível e título editorial."
---

# Reels tech editorial

**Editor IA é um projeto de @duweneto.** Uso exclusivo de assinantes ativos com acesso ao Editor IA. Revenda e redistribuição proibidas. [Leia a licença e as exceções](../../../LICENSE.md).

Após `editar-video`, marque onde a fala muda de tese para demonstração. Comece no rosto, reserve o painel para a interface real e amplie só o controle acionado. Na comparação, mantenha a mesma escala e destaque apenas a diferença. Não revele o resultado antes do clique.
Para planejar, adapte `references/plan.example.json` desta pasta e confira com `python scripts/validate_plan.py references/plan.example.json --allow-missing-assets` (requer `jsonschema`). Na validação final passe seu arquivo e `--root` com a pasta do projeto e retire a opção de arquivos ausentes.
Esse plano é um guia intermediário. Converta os quadros em segundos usando o fps do projeto e escreva `cenas.json` conforme `templates/editorial-tech/README.md`. Da raiz rode `node templates/editorial-tech/montar.mjs projetos/<nome>`. Confira o recorte da cabeça e o tamanho do cursor na prancha. Refaça a cena quando o painel encobrir a ação.
