# Do roteiro ao MP4

## Primeira execução

Trabalhe na cópia da pasta da skill. Confira se Node.js 22, npm, FFmpeg com libx264 e ffprobe estão disponíveis. O teste foi feito em Windows com Node 22.23.4. Na primeira instalação o npm precisa baixar as bibliotecas, incluindo o componente nativo do Canvas para a plataforma local. No Windows use `npm.cmd` se o PowerShell não executar `npm`.

```sh
node --version
ffmpeg -version
ffprobe -version
npm ci --ignore-scripts --no-fund --no-audit
node scripts/grafite.cjs prancha references/exemplo.json arte
```

Abra `arte/folha-1.jpg` e os arquivos `cena-*.jpg`. A prancha mostra uma posição de cada cena, sem prever todos os momentos da animação. Mostre a prancha para aprovação antes de animar.

De volta à pasta que contém `package.json`, faça a prévia. Confira as passagens antes do render final.

```sh
node scripts/grafite.cjs previa references/exemplo.json previa.mp4
node scripts/grafite.cjs render references/exemplo.json final.mp4
```

A prévia é de 540 × 960 a 30 fps. O final é H.264 em 1080 × 1920 a 60 fps, com amostragem temporal extra junto às passagens. O motor verifica dimensões, contagem de quadros, taxa e presença da faixa de áudio. Nenhum destino pode existir previamente. Para repetir, dê outro nome à saída.

## Plano novo

Comece por [exemplo.json](exemplo.json), o filme mudo de 12 s, ou [catalogo.json](catalogo.json), uma sequência de testes de 18 s com os outros recursos. Mantenha as imagens de exemplo junto do catálogo se mover o JSON. Grave o seu plano em UTF-8. Abaixo, um exemplo independente de troca de verbo.

```json
{
  "titulo": "O que muda?",
  "duracao": 4,
  "cenas": [
    {"t": 0, "tipo": "texto", "apoio": "O que", "texto": "muda?"},
    {"t": 1.6, "tipo": "troca", "apoio": "O gesto", "de": "descrever", "texto": "mostrar", "pico": 2.9, "entrada": "subida"}
  ]
}
```

- **Tempo**. `duracao` e `t` são segundos absolutos. Inicie em 0 e siga em ordem crescente. A próxima entrada encerra a cena atual. O último plano vai até `duracao`. Os tempos são arredondados para o quadro mais próximo a 60 fps.
- **Conteúdo**. Toda cena exige `tipo`, `t` e `texto` com uma linha curta. Use `apoio` para o contexto. O motor mede as fontes e recusa frases que ficariam pequenas. Divida a ideia em mais de um plano ou encurte o texto na tela sem mudar o sentido da fala.
- **Prancha**. Os campos `titulo` e `marca` pertencem ao projeto. Em cada cena, use `fala` para registrar o trecho literal, `visual` para a imagem e `motion` para a ação. Esses campos documentam a intenção. Para mudar o desenho, altere os parâmetros visuais ou o código.
- **Ponto forte**. `pico` é o tempo absoluto do gesto em `troca`, `selecao`, `pilha`, `onda`, `volume` e `tecla`. Padrão de 54% da ação. Mantenha entre 30% e 75%. Para chegar mais cedo ou tarde, desloque a entrada ou o final do plano.
- **Repetição**. Com `loop: true`, abra com `lente` e some 0,56 s ao mínimo da última cena. Esse trecho final volta à lente e fica fora do cálculo de `pico`. A faixa sonora precisa ter uma emenda preparada à parte.
- **Fundo**. Escolha `claro` ou `escuro` em `fundo`. Por padrão, seleção, pilha, pausa e tecla usam papel. Os outros usam grafite. Preserve o fundo escuro em `digitar` para manter o contraste.
- **Transições**. Use `entrada` na cena que chega. `corte` é imediato. `subida` desloca o conteúdo verticalmente. `iris` revela um círculo. `mergulho` aproxima a câmera. `encaixe` combina as formas com uma fusão curta. As transições animadas começam cerca de 0,136 s antes de `t` e acabam 0,16 s depois. Proteja as palavras dos dois lados.
- **Passagens específicas**. Para sair do centro da objetiva e revelar a câmera do aparelho, use `lente` seguida por `celular` com entrada `mergulho`. Para desenrolar o espectro, use `falante` seguido por `onda` com entrada `encaixe` e o mesmo fundo. Outras metamorfoses exigem desenho específico.

## Catálogo de ações

| Tipo | O que se vê | Mínimo |
|---|---|---|
| `lente` | A objetiva desmontada se alinha e fecha a íris | 1,4 s |
| `celular` | Aparelho gira. Sem foto, mostra o texto na tela. Com `imagem`, mostra a captura e o título acima | 1,9 s |
| `texto` | Palavra e sublinhado. Use `semTraco: true` para retirar o risco | 0,7 s |
| `troca` | O conteúdo de `de` é substituído por `texto` sob a mesma linha de apoio | 1,5 s |
| `selecao` | Um cursor inverte o contraste do termo-chave | 0,7 s |
| `escrita` | Cursiva inclinada com risco desenhado | 0,7 s |
| `volume` | Letras ganham relevo metálico | 0,7 s |
| `moeda` | Giro de face, borda e pouso. `selo` grava até 3 caracteres, por padrão R$ | 0,7 s |
| `pilha` | Moedas chegam, empilham e se dispersam. Aceita `selo` | 1,8 s |
| `falante` | Cone e espectro circular reagem ao áudio | 0,7 s |
| `onda` | Marcador chega ao centro da onda | 0,7 s |
| `pausa` | Duas barras se afastam | 0,7 s |
| `disco` | Vinil gira sob o reflexo | 0,7 s |
| `tecla` | A tecla afunda e retorna. Use uma palavra curta | 0,7 s |
| `digitar` | Texto digitado em um campo e toque na seta | 1,6 s |
| `imagem` | Foto ou tela local. Campo `imagem` obrigatório | 0,7 s |

Use caminhos de mídia relativos ao arquivo JSON. São aceitos PNG, JPEG e WebP. O mínimo técnico não garante leitura. Dê mais tempo a telas detalhadas. Para adicionar uma ação, edite `cenasTipos`, os limites em `lerPlano` e `checarTexto`, a função `conteudo` e, se necessário, a transição em `draw` na sua cópia do [motor](../scripts/grafite.cjs). O centro horizontal local é x = 0. Use o tempo da cena em segundos ou a fração `p` de 0 a 1 para manter o movimento independente da taxa de saída.

## Quando houver áudio

Passe uma faixa já montada no último argumento em todas as etapas. O motor mede a energia em janelas de 8 ms, preserva a primeira faixa de áudio em uma nova codificação AAC e admite diferença máxima de 0,08 s entre o plano e o som. Sem áudio, a onda é ilustrativa e o MP4 fica mudo. A sincronização por palavra é definida no plano.

```sh
node scripts/grafite.cjs prancha plano.json arte-voz voz.wav
node scripts/grafite.cjs previa plano.json prova-voz.mp4 voz.wav
node scripts/grafite.cjs render plano.json final-voz.mp4 voz.wav
```

Se o áudio não couber, verifique a duração real com ffprobe. Compare o primeiro e o último fonema com a montagem. Ajuste o plano e preserve as pausas antes de repetir. Não acelere a voz para fazer caber uma composição antiga.
