# Editor IA — seu editor de vídeo com Claude/Codex

**Editor IA é um projeto de @duweneto.** Uso exclusivo de assinantes ativos com acesso ao Editor IA. Revenda e redistribuição proibidas. [Leia a licença e as exceções](LICENSE.md).

[Ver as 38 skills](SKILLS.md) · [Instalar o kit](SETUP-PROMPT.md) · [Novidades](CHANGELOG.md)

Para começar, peça “faça um mini-doc 3D no papel sobre a minha marca” ou “edite esta entrevista em Lutz C e ajuste a trilha sob a voz”. Consulte o catálogo para ver quais formatos usam um motor próprio e quais orientam a edição.

Você joga um vídeo, escolhe um estilo e recebe o vídeo editado: cortado, legendado, com animações e áudio nivelado. E ainda copia o estilo de edição de qualquer criador que você admira.

## Começar (uma vez)
1. Instale o **Claude Code** ou o **Codex** (visto na aula).
2. Crie uma pasta vazia, por exemplo `Documentos/EditorIA`, e abra essa pasta no Claude Code ou no Codex.
3. Abra o arquivo [SETUP-PROMPT.md](SETUP-PROMPT.md), copie o prompt e cole como primeira mensagem. O agente baixa este kit para a pasta, instala tudo, testa e faz as perguntas da sua marca.

Prefere baixar na mão? Botão verde **Code → Download ZIP** nesta página, extraia, abra a pasta extraída no Claude Code/Codex e cole o mesmo prompt (ele percebe que o kit já está lá).

## Usar (sempre)
1. Coloque o vídeo em `entrada/`.
2. Peça: **"edita entrada/meu-video.mp4"** (ou "… no estilo editorial-tech").
3. Se o vídeo tiver cenas gráficas (cards, telas, cabeça sobre o painel), o agente mostra antes uma **prancha com um quadro de cada cena**: aprove ou peça ajustes. Só depois ele renderiza.
4. Pegue o resultado em `saida/`. Assista **com som** antes de postar.

O vídeo pode estar em qualquer pasta: arraste o arquivo para a janela do agente e peça "edita esse vídeo". Ele nunca altera o original.

Quer ajustar? Peça em português: *"troca a cor da legenda para amarelo"*, *"tira o card dos 12 segundos"*, *"deixa mais rápido"*.

## O que ele faz por você
- **Entende o pedido:** pode pedir do seu jeito ("encurta esse vídeo", "deixa premium", "faz cortes dessa live"). O agente lê sua marca e seu gosto, monta o briefing, pergunta só o que for decisão sua (no máximo 3 perguntas, com opções) e escolhe o caminho.
- **Diretor criativo:** em motion, anúncio ou vídeo com muitas cenas gráficas, ele primeiro escreve o roteiro com retenção, faz o storyboard plano a plano e mostra uma prévia quadro a quadro. Só anima depois do seu ok.
- **Aprende seu gosto:** tudo que você aprova ou reprova vai para `marca/gosto.md`, e fatos, aprendizados e entregas ficam em `marca/memoria/`. O que você reprovou não volta.
- **Várias marcas:** edita para clientes ou mais de um projeto? Cada um ganha `marcas/<nome>/` com identidade e memória próprias (veja `marcas/README.md`).
- **Editor:** corta pausas e tomadas repetidas, legenda palavra a palavra, zoom na palavra-chave, tela dividida com o slide, B-roll, áudio nivelado. Vídeo longo vira tutorial curto (ele propõe a estrutura antes).
- **Motion:** HyperFrames, Motion Graphics Pro (GSAP/CSS 3D), exemplos 3D prontos em `templates/motion-3d/` e o motor de cenas do `reconstruir-video` (recria um vídeo de referência cena a cena, com a sua voz e a sua marca).
- **Biblioteca:** referências da turma e seus projetos num feed só (veja abaixo).
## Biblioteca
Peça ao agente "abre a biblioteca" (ou rode `node scripts/biblioteca.mjs`) e abra http://127.0.0.1:9127/. É um feed só, com as referências da turma e os seus projetos:
- **Assistir**: clique na capa e o vídeo toca no próprio card.
- **Usar como referência**: copia um pedido pronto (editar no estilo, copiar o estilo, fazer um motion parecido ou usar um projeto seu como base). Cole no Claude Code ou no Codex.
- **Templates**: modelos de edição prontos do kit (ex.: `editorial-tech`). "Usar como referência" pede ao agente para editar o seu vídeo com ele, já com a sua marca.
- **Meus projetos**: ao terminar cada edição, o agente guarda o projeto aqui, com capa e uma prévia leve.
- **Pastas**: crie em "＋ Pasta" e organize qualquer card pelo menu ⋯.
- **Remover**: referências da turma ficam ocultas só para você; seus projetos vão para a lixeira e podem ser restaurados.

Também dá para pedir ao agente: *"guarda esse projeto na pasta Anúncios"*, *"apaga o projeto teste"*, *"libera espaço dos projetos antigos"*. Veja [como a biblioteca funciona](biblioteca/README.md).

## Estilos prontos
| Estilo | Para quê |
|---|---|
| `legenda-viral` | Reels falado: rosto, legenda grande e rápida, zooms nas ênfases |
| `editorial-tech` | Conteúdo premium: layouts que mudam com a fala, cards, cabeça saindo do painel |
| `aula-split` | Cortes de aula/live: slide em cima, você embaixo |
| `minimalista` | Podcast, entrevista, depoimento: limpo e elegante |
| `doc-tech` | Documental investigativo: foto de arquivo, câmera que viaja pelo cenário, número gigante, uma palavra em vermelho |

Crie o seu: copie um arquivo de `estilos/`, mude o que quiser e peça "usa o estilo <nome>".

## Copiar o estilo de um criador
Peça: **"copia o estilo deste vídeo: <link>"** (Reels, YouTube, Shorts ou TikTok). Melhor ainda: mande 2–3 vídeos do mesmo criador, porque o estilo é o que se repete entre eles.

O agente baixa o vídeo, mede o ritmo (cortes, pausas, animações), as cores e o áudio, olha quadro a quadro (legenda, fontes, layouts, gancho) e escreve uma receita nova em `estilos/`. Depois ele **prova**: edita um vídeo seu nesse estilo, compara com a referência e ajusta até bater. A partir daí é só pedir "edita entrada/x.mp4 no estilo <nome>".

Ele copia a **linguagem** da edição, não a identidade: as cores e a logo continuam as da sua marca, e nada do vídeo do criador entra no seu. O vídeo baixado é só para estudo. Se o Instagram pedir login, o agente explica as opções; a mais simples é salvar o vídeo no celular e arrastar o arquivo para `referencias/`.

## Motion design
Peça: *"faz um motion de 10 s anunciando X"*. Antes, coloque prints e vídeos que você gosta em `referencias/`. O agente mostra um **storyboard** primeiro; só depois de você aprovar ele anima e renderiza.

### Motion Graphics Pro

A skill `motion-graphics-pro` está incluída para Codex e Claude Code, com direção, tipografia cinética, CSS 3D, transições, trilha/SFX procedural, render por Playwright + FFmpeg e auditoria de faixa segura. Peça: **"Use motion-graphics-pro para criar uma vinheta de 10 segundos com a minha marca"**.

Inclui quatro referências técnicas, template e ferramentas. O agente cria o projeto com `node scripts/criar-motion-pro.mjs <nome>`, instala as dependências locais e mostra o storyboard antes de animar. Não inclui a biblioteca pessoal de referências nem skills de licença individual. Para o fluxo HyperFrames, continue usando `motion-design`.

## B-roll (imagens de apoio)
Peça: *"edita entrada/meu-video.mp4 com b-roll nas partes em que eu cito notícias"*, ou só *"põe b-roll no minuto 0:12"*. O agente prioriza os arquivos que você fornecer. Para buscar material externo, ele confere a fonte e os direitos de uso, registra a origem em `projetos/<nome>/broll/ORIGEM.md` e mostra uma prévia para você aprovar antes de inserir. Se não for possível confirmar os direitos, cria um gráfico original ou deixa o trecho sem B-roll.

## Pastas
`entrada/` seus brutos (nunca alterados) · `saida/` vídeos prontos · `projetos/` bastidores de cada edição (os guardados aparecem na biblioteca) · `biblioteca/` o feed · `marca/` sua identidade e memória · `marcas/` outras marcas · `estilos/` receitas · `referencias/` inspirações e vídeos de referência · `fontes/` fontes livres · `scripts/` ferramentas.

Seus vídeos, projetos, referências e logo ficam fora do Git (veja `.gitignore`): nada disso sobe se você usar o kit num repositório.

## Atualizar o kit
**É automático:** no começo de cada conversa, o agente confere se saiu versão nova. Se saiu, ele mostra as novidades e pergunta se pode atualizar. Também dá para pedir a qualquer hora: *"tem versão nova do kit?"* ou *"atualiza o kit"*.

A atualização nunca mexe em `entrada/`, `saida/`, `projetos/`, `referencias/`, `marca/` e `marcas/`. Funciona com Git ou com o kit baixado em ZIP: com Git, suas alterações ficam num commit local; sem Git, o que for substituído vai para `.backup-atualizacao/`. Versão atual em [VERSION](VERSION), novidades em [CHANGELOG.md](CHANGELOG.md).

Quer receber e-mail a cada versão? Nesta página do GitHub, clique em **Watch → Custom → Releases**.

Na mão: `node scripts/atualizar.mjs checar` (só confere) ou `node scripts/atualizar.mjs` (atualiza).

---
Fontes incluídas: Inter e Instrument Serif (SIL Open Font License, veja `fontes/OFL-*.txt`). Motor de vídeo: [HyperFrames](https://hyperframes.heygen.com). Download de referências: [yt-dlp](https://github.com/yt-dlp/yt-dlp).
