# Lutz B · Motion Preto na prática

## O que o modelo recebe

O script compõe imagem e legenda sobre um corte limpo com áudio já sincronizado. Faça seleção de falas, transcrição, edição de som e cortes no EDITOR-IA antes desta etapa. O modelo preserva a ordem da base a partir do segundo zero. Não reconhece sozinho quem fala.

Na raiz do kit use Node.js 22, FFmpeg e FFprobe. Rode `npm install --no-save --ignore-scripts gsap@3.14.2 @napi-rs/canvas@1.2.1`. Anton e Bebas Neue estão em `fontes/`. Para trocar a pasta, defina `LUTZ_FONTES`.

## Como adaptar o plano

Duplique [exemplo.json](exemplo.json). É um recorte técnico de 12,03 s com tempos de exemplo. Substitua todos os tempos e o conteúdo ao trabalhar com outro vídeo. Use segundos decimais contados na montagem, não no bruto.

- `end` marca o fim da montagem. Faça a voz concluir antes dele. Base local em SDR, pixels quadrados, rotação já corrigida e primeira faixa com a voz. Prefira 30 fps.
- `intro` contém `lead` (preparação), `pivot` (opcional, numeral curto), `main` (núcleo) e `end` (fim do primeiro bloco). A soma das linhas deve reproduzir o gancho. Não force um número.
- `caps` começa em zero. Cada linha tem `t`, `s` e `wt`. Use `b` opcional para terminar antes de uma pausa. Em `{"t":2.1,"s":"uma *ideia clara","wt":[0,0.18,0.52]}` a palavra em destaque entra aos 2,28 s. Cada tempo é relativo ao início da linha, um por palavra. Use só um asterisco antes do destaque. `keys` aceita uma lista de palavras em maiúsculas para destaque automático. Retire as do exemplo que não se aplicarem.
- `items` é opcional. Até três falas consecutivas, com `t` igual ao início de cada legenda, `lead` e `tail` formando a frase completa. Se não houver enumeração, use `[]`. Não acrescente categorias ausentes da fala.
- `camera` começa em zero. Cada entrada traz `t`, `x` (eixo do rosto dividido pela largura da base), `y` (fração do excesso vertical a cortar acima, de 0 a 1), `zoom` (comece com 1) e `cut` (verdadeiro no início de cada novo plano). Um rosto no centro usa `x` de 0,5. Para rosto de perfil, considere a orelha e os fones ao estimar o centro. Use rastreamento do estúdio ou meça pontos por plano. O script interpola até o próximo ponto e não cruza cortes. Confira o primeiro e o último quadro de cada plano.
- `vis` é a sequência de ilustrações. Comece com `{"t":0,"what":"talk"}`. Na abertura, a pergunta e os itens têm prioridade. Após o último item ou o título, use o instante da fala para disparar o objeto desejado. Volte a `talk` quando o rosto precisar de mais espaço. Cada evento dura até o próximo.
- `symbols` exige um a três nomes do catálogo para a abertura. Em uma enumeração, use um por item e na mesma ordem. Sem lista, use um símbolo central, retire `pivot` e defina `items` como `[]`. Exemplo para uma metáfora de perda de clientes, `["balde"]` na abertura e depois `balde`, `consulta` e `velcro` em `vis`, somente quando a narração justificar.

## Catálogo de ilustrações

- **Alimentação.** `cenoura`, `salada`, `carne`, `cafe`, `grao`, `choco`, `pao`, `geleia`, `manha`, `cereal` e `panela`.
- **Relações do exemplo.** `trio` reúne cenoura, porção e relógio. `prato` alterna salada, carne e salada. `porcao` varia quantidade. `link` liga cenoura a porção. `dupla` contrapõe cenoura e anéis de cebola. `medo` risca arroz e pão. `ordem` liga pão ao cálculo energético. Use essas combinações apenas se coincidirem com a fala. Para tempos diferentes, prefira cenas individuais ou ajuste os tempos internos na cópia do job.
- **Outros conceitos.** `relogio`, `calc`, `mente`, `coracao`, `foco`, `bola`, `livro`, `treino`, `agenda`, `fone` e `ritmo`.
- **Fidelização.** `balde`, `pessoas`, `casal`, `retorno`, `consulta`, `lembrar`, `velcro`, `laco`, `aliancas` e `carteira`. O balde inclina e deixa escapar a água. A agenda vira as folhas. O velcro aproxima os dois lados e mostra o contato.

Para outro objeto, copie o script para o job, acrescente o nome ao vetor `catalog` e implemente o caso em `art(id,u,D)`. O ponto (0,0) é o centro de uma superfície de 940 × 476 px. Reserve margens. `u` é o tempo local em segundos e `D` é a duração da cena. Use `group`, `path`, `gr`, `E`, `S` e `K` para transformar, desenhar e suavizar o movimento. Anime a ação relevante, como uma agenda abrindo. O compositor já faz entrada, saída e suavização.

## Execução local

Teste a partir da raiz do kit. Use uma montagem de pelo menos 12,04 s para o exemplo. Na produção ajuste o plano à fala.

```powershell
$skill = '.agents/skills/lutz-b-motion-preto'
$motor = Join-Path $skill 'scripts/lutz.cjs'
$plano = Join-Path $skill 'references/exemplo.json'
$base = 'entrada/base.mp4'
$pasta = 'projetos/lutz'
New-Item -ItemType Directory -Force -Path $pasta | Out-Null
$prova = Join-Path $pasta 'lutz-b-motion-preto-teste.jpg'
$video = Join-Path $pasta 'lutz-b-motion-preto-teste.mp4'
node $motor $base $plano $prova check
if ($LASTEXITCODE -ne 0) { throw 'Revise o plano e o ambiente.' }
node $motor $base $plano $prova proof
```

Inspecione a prova. Ajuste enquadramento e leitura. Depois, com o plano validado e a prancha pronta, execute a exportação.

```powershell
node $motor $base $plano $video render
if ($LASTEXITCODE -ne 0) { throw 'Confira os alertas antes de entregar.' }
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,duration,nb_frames -of compact $video
ffmpeg -v error -xerror -i $video -f null -
```

`check` valida a estrutura, as dependências e amostras do desenho em memória. `proof` gera uma folha de até 24 quadros. `render` cria um MP4 H.264 com áudio AAC a 48 kHz. Código 2 indica alerta de enquadramento ou tipografia a verificar. Código 1 indica falha. Arquivos parciais ou com alertas não são entrega final. Refaça com novo nome, escute a voz, retranscreva e revise visualmente.

Confira o rosto no centro óptico, textos na faixa aproximada de x 85 a 950 e y 190 a 1460, o áudio sem cortes e a duração coerente com o plano. Em uma comparação entre estilos, congele a montagem e compare o áudio decodificado. O modelo de teste gera 361 quadros.
