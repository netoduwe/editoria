# Receitas de plano

Tempo sempre em segundos. `w(f,i)` = início da palavra `i` da frase `f`; `fim(f)` = fim da frase. `r(t,a,b,curva)` vai de 0 a 1; `v(t,a,b,x,y,curva)` vai de x a y. Curvas: `s` suave, `i` acelera, `o` freia, `io` os dois, `l` reta, `b` passa do ponto e volta.

Um plano é `cena(nome, início, fim, { fundo, mov, baixo, tres, cima })`:

| Campo | Para quê |
|---|---|
| `baixo(g,t)` | desenho 2D atrás do 3D: papel, cartão, número gigante |
| `tres(t)` | chama `so({...})` e devolve `{ cena:S, cam, n, luz:Z.sol, lente, foco, brilho, limiar, vinheta, exp }` |
| `cima(g,t)` | textos e escurecimentos |
| `mov: t => n` | subquadros do 2D. 1 parado, 5 a 9 em transição, 14 em mergulho rápido |

`n` são as amostras do 3D: 14 no geral, 20 a 26 com muito desfoque. As cenas se encostam: o fim de uma é o início da outra, sem buraco.

Os códigos a, b e c identificam estudos de planos. Use as técnicas abaixo no exemplo incluído em `assets/projeto/cenas/filme.js`.

| Receita | Como fazer | Onde ver |
|---|---|---|
| **Objeto no papel** | `papel(g,t)` em `baixo`; objeto por `so({com:[obj], sombra:y})`; câmera `orb` entre 65 e 90 graus de altura, chegando perto bem devagar; texto dos dois lados | `xicara`, `frente` (a) |
| **Mergulho no objeto** | distância da câmera cai de ~30 para ~1 em 0,4 s com curva `i`, rolagem leve, escurece nos últimos 0,14 s; o plano seguinte começa de cima e freia com `o` | `xicara` → `fogueira`, `campo` (a) |
| **Objeto vira mundo** | o mesmo objeto recebe cenário por cima (prisão nasce do mostrador): anime a escala vertical do cenário de 0 a 1 | `campo` (a) |
| **Número gigante atrás** | `gigante()` em `baixo` e o 3D na frente cobrindo a base; o número conta até o valor no tempo em que a voz diz | `fogueira`, `numero` (b) |
| **Cartão vermelho** | `cartao(g)`; ano ou palavra enorme em vermelho escuro, texto claro por cima, algo caindo ou crescendo | `preco`, `essafoi`, `grandefuga` (b) |
| **Linha que conta** | gráfico simples desenhado no ritmo da frase, com ponto na ponta. Sem escala, é ilustração: não ponha números | `preco` |
| **Gaveta de arquivo** | `K.arquivo({retrato, foto2}, {orgao, nome, anos, selo, gaveta, aba})`; gaveta abre em 0,7 s, pasta sobe, capa gira se houver ficha para mostrar | `arquivo`, `arquivo` (a) |
| **Foto quente** | foto antiga em close, sépia leve, vinheta; entra girando e sai para baixo; sublinhado vermelho à mão | `cartas` (a), `usou` (c) |
| **Chave liga e desliga** | pílula larga; o botão é o objeto; cada lado mostra um mundo | `trato` (a) |
| **Pinos-gente** | `K.multidao(n).poe(k,x,y,z,escala,giro,tomba)`; um pino maior é o personagem, os outros são a multidão; tombar = perda | `gerald` (a), `fila200` (b), `cinquenta` (c) |
| **Raio X** | `lente(g,x,y,R, desenha)` mostra o interior só dentro do círculo, seguindo a frase | `cronografo` (a) |
| **Corte por forma** | o último quadro de um plano e o primeiro do outro têm a mesma forma no mesmo lugar e tamanho (círculo → anel → túnel) | `aneis`, `tunel` (b) |
| **Apagar a luz** | intensidades caem em 3 quadros junto com um estalo; volta com fachos | `comorolex` (b) |
| **Foto vira pó** | recorte a foto em grade de grãos; cada grão sai em tempo próprio, de um lado para o outro | `semprova` (c) |
| **Parede de telas** | `miniatura(t, largura)` traz outros planos do filme como janelinhas para recapitular | `mapa`, `selaco` (c) |
| **Laço** | última cena termina com a câmera, luz e papel da primeira; texto sai 0,15 s antes do fim | `gole`, `selaco` (c) |

## Criar o protagonista

- Louça, vidro, ferramenta redonda: perfil girado (`LatheGeometry`), como a xícara. Canos e alças: `TubeGeometry`. Tecido e pacote: caixa com vértices arredondados e trama desenhada em canvas, como a saca.
- Muitos iguais: `InstancedMesh`, com cor, giro e posição um pouco diferentes em cada um. Sem isso, parece parede de tijolo.
- Fogo e brasas: `fogo([[x,y,z,largura,altura,semente],...])` e `brasas(n)`. Atualize `u.t` e `poe(t)` em todo quadro.
- Detalhe de verdade nas bordas: filete, costura, reflexo, espessura. É a borda que entrega objeto barato.
- Registre com `extra(obj)` e cite em `so({com:[obj]})`.

## Som

Ordem de importância: voz, batida grave no número ou na virada, vento na troca de plano, som do objeto (gaveta, papel, fogo). Use `"pico"` para o ponto mais forte cair no corte e `"ini"` para sons contínuos. Voz de 8 a 10 dB acima dos efeitos e ~13 dB acima da música. Se a música tem uma virada, ajuste `entrada` para ela cair no primeiro plano escuro.
