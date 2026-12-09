# Várias marcas

Edita para mais de uma marca (sua, de clientes, de um projeto)? Cada uma ganha uma pasta aqui, no mesmo formato de `marca/`.

```
marca/                 sua marca principal (padrão quando o pedido não diz qual)
marcas/<nome>/         uma pasta por marca extra
  design.md            identidade: cores, fontes, logo, tom, CTA, estilo padrão
  gosto.md             decisões: o que foi aprovado e reprovado, com data
  MEMORY.md            regras ativas + índice (o agente lê primeiro)
  memoria/fatos.md         verdades verificadas (produto, preço, link, público)
  memoria/conhecimento.md  o que funciona e o que falha nesta marca
  memoria/entregas.md      vídeos entregues e resultado
  logo/  assets/       logos, telas do produto, mockups, prints oficiais
```

**Criar uma marca:** copie `marcas/_modelo/` para `marcas/<nome>/` e preencha o `design.md` com dados reais. Ou peça ao agente: "cria a marca <nome>".

**O que fica na marca e o que fica no kit:** skills, estilos, templates e scripts são do kit e servem a todas as marcas. A marca diz qual usar: `estilo_padrao` no `design.md` e regras próprias no `MEMORY.md`.

**Como o agente escolhe:** o briefing do projeto tem a linha `Marca:`. Sem ela, vale `marca/`. Onde uma skill fala em `marca/`, leia a pasta da marca do pedido.

O atualizador do kit nunca sobrescreve `marca/` nem `marcas/`; só cria arquivos novos que faltarem.
