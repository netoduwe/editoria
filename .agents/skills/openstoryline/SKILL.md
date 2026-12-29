---
name: openstoryline
description: "Conduzir revisões por conversa usando uma instalação externa do OpenStoryline."
---

# OpenStoryline

**Editor IA é um projeto de @duweneto.** Uso exclusivo de assinantes ativos com acesso ao Editor IA. Revenda e redistribuição proibidas. [Leia a licença e as exceções](../../../LICENSE.md).

Confirme a instalação e as ferramentas de sessão, importação, prévia e exportação expostas pelo servidor local. Não inclua chaves no briefing. Se não estiver disponível, ofereça o fluxo local `editar-video` e identifique explicitamente o motor usado.
Crie uma sessão por projeto e importe somente as mídias autorizadas. Registre o identificador local da sessão e a relação entre origem e trecho. Para cada pedido anote o intervalo, a instrução e o que deve permanecer intacto. Salve a versão anterior e solicite uma prévia do trecho com dois segundos de contexto. Verifique se houve alteração involuntária de áudio ou duração nos trechos vizinhos. Exporte para caminho novo e valide o MP4 fora do servidor com `node scripts/verificar.mjs "saida/versao.mp4"`.
