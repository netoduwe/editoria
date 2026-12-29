# Como escrever cenas

O `cenas.py` do projeto tem uma função por `id` do roteiro. O jeito mais rápido é copiar a cena do modelo mais parecida e trocar poses e objetos.

```python
from blender import objetos as O
from blender.boneco import atua, p
from blender.util import quadra, salto

def cozinha(c):
    abre = c.w("panela", .4)                       # instante em que "panela" é dita
    aviso = c.poe(O.letreiro("Ops!", c.cores["cor2"], .36), 0, 1.98, .3)
    pose = [(-9, p("calma", z=.3, giro=.3)),       # pose inicial
            (abre - .1, p("susto", maoE=[-.4, 1.1, .2], maoD=[.4, 1.1, .2]), .45)]
    def quadro(t, fala):
        c.heroi.poe(atua(t, pose), t, fala)
        c.move(aviso, t=salto(t, abre, .5))
    return dict(cenario="sala", quadro=quadro, sons=[(abre, "pop")],
                camera=[(c.de, *quadra(0, .3, .42, .70, -.12)), (c.ate, *quadra(0, .3, .46, .70, .04))])
```

## O que a cena devolve
- `cenario`: `"quarto"`, `"sala"`, `"fora"` ou `"palco"`.
- `camera`: lista de `(instante, posição, alvo)`, com o ângulo da lente como quarto item se quiser (padrão 37). O caminho é suavizado sozinho.
- `quadro(t, fala)`: arruma tudo para o instante `t`. `fala` (0 a 1) mexe a boca; passe 0 se o personagem estiver calado.
- `sons`: `(instante, nome, volume)`. Nomes: `pop`, `plim`, `certo`, `toque`, `travou`, `pano`, `passo`, `peso`, `brilho`, `ar`.
- Opcionais: `clima`, função de `t` que devolve `(luz, frio)`; `tremor`, função de `t`; `lente`, desfoque do fundo de 0 a .04.

O quadro precisa depender só de `t`, porque os quadros são feitos fora de ordem. Não use sorteio nem relógio: use `dado(semente)`, `onda` e `vento`. Crie objetos no começo da função, nunca dentro de `quadro`.

## O que vem em `c`
- **Tempo:** `de`, `ate`, `w(palavra, reserva, fim)`. Se a palavra não existir, vale a fração `reserva` da cena.
- **Objetos:** `poe(objeto, x, y, z, giro, tamanho)` coloca na cena; `move(objeto, x=, y=, z=, rx=, ry=, rz=, t=)` muda só o que for citado; `segura(objeto, "D", posição, rotação)` prende na mão, chamado em `quadro` depois de `heroi.poe`.
- **Personagem:** `heroi`, `heroi.no_mundo("lombar")` (também `"peito"` e `"topo"`).
- **Marca:** `cores`, `marca`, `logo(largura, altura)`, `cam` (a câmera).

De `blender.util`: `passo(t, início, duração)` vai de 0 a 1 suave; `salto` faz o mesmo com mola; `mix`, `prende`, `onda`, `vento`, `dado`.

## Poses
Cada item é `(instante, p(cara, campo=valor), duração)`. O que não for citado continua como estava; `p()` sem cara mantém o rosto. Medidas em metros, ângulos em radianos.

| Campo | Efeito |
|---|---|
| `x`, `y`, `z`, `giro` | lugar no chão, altura e para onde o corpo aponta |
| `quadril`, `qx`, `qz` | altura do quadril (.64 em pé, .53 agachando) e deslocamento |
| `inclina`, `lado`, `reto` | tronco para a frente, para o lado, e quanto a coluna fica reta |
| `cabX`, `cabY`, `cabZ` | cabeça para baixo, para o lado e tombada |
| `maoE`, `maoD`, `punho`, `abre` | mãos `[x, y, z]`, quanto a mão fecha (0 aberta, 1 fechada) e abertura dos cotovelos |
| `peE`, `peD`, `peInc` | pés `[x, y, z]` e inclinação |
| `estica`, `treme` | corpo encolhe (-.10) ou estica (.07) sem mudar de peso; tremor de susto ou medo, 0 a 1 |
| `pulo`, `balanca`, `tomba` | salto, balanço lateral e para a frente do corpo todo |
| `rosto` | `olho`, `px`, `py` (olhar), `sobra` (sobrancelha), `brava`, `sorriso`, `boca`, `redondo`, `cora`, `suor`, `dente` |

Mãos e pés são relativos ao personagem. Braço alcança cerca de meio metro.

Caras: `calma`, `feliz`, `riso`, `susto`, `dor`, `medo`, `triste`, `duvida`, `cansada`, `foco`, `alivio`.

## Objetos em `blender.objetos`
- **Casa:** `cama`, `sofa`, `cadeira`, `vaso`, `janela`, `quadro`, `abajur`, `galao`, `meia`.
- **Movimento:** `haltere`, `kettlebell`, `tapetinho`, `videozinho(cor, pose)`, `bolacha(cor, pose)`. Poses: `alonga`, `gato`, `ponte`, `gira`, `senta`, `joelho`.
- **Fora:** `arvore`, `nuvem`.
- **Comunicação:** `celular`, `calendario(texto, cor)`, `nota()` (dinheiro), `Cartao(largura, altura, pinta)`, `letreiro(texto, cor, altura)`, `imagem(arquivo, largura, altura)`, `seta(cor)`.
- **Efeito:** `Dor()` e `Confete()`; os dois têm `poe`, chamado em `quadro` (veja `meia` e `marca` no modelo).

`Cartao` serve para quase tudo: tela, placa, calendário, embalagem. `pinta(x)` desenha em pixels, com `x.l` e `x.a` de tamanho e estes comandos, que podem ser emendados: `ret(x, y, largura, altura, canto, cor)`, `elipse(cx, cy, rx, ry, cor)`, `poli(pontos, cor)`, `quebrada(pontos, grossura, cor)`, `texto(texto, cx, base, tamanho, cor)`, `picto(pose, cx, cy, tamanho, cor)`. Para animar o desenho, chame `cartao.refaz(nova_funcao)` em `quadro`.

Objeto que não existe: monte com as formas de `blender.base` (`bloco`, `esfera`, `cano`, `torno`, `extruda`), material `desenho(cor)`, contorno com `traco(objeto)` e junte tudo com `grupo(...)`:

```python
from blender import base as B
caneca = B.grupo(B.traco(B.torno([(.09, 0), (.1, .2)], B.desenho("#F2664B"))), B.traco(B.anel(.05, .012, B.desenho("#F2664B"), .11, .1, 0, "xy")))
```

## Enquadramento
`quadra(x, z, alt, pes, giro)` calcula a câmera pelo resultado: a personagem que está em `x`, `z` ocupa `alt` da altura do quadro e pisa em `pes` (0 é o topo, 1 é a base). `giro` dá o ângulo de três quartos.
- Corpo inteiro: `alt` .42 a .46 e `pes` .69 a .74. A legenda fica logo abaixo dos pés.
- Susto ou piada: aproxime de .45 para .56 em dois décimos de segundo.
- Rosto: `alt` .72 e `pes` .89.
- Letreiro ou placa acima da cabeça: `alt` .34 a .38.
- Duas pessoas: uma em x -.45, outra em x .45, `alt` .36.
- Mude o `giro` devagar durante a cena (perto de .15): é o que mostra que o cenário tem volume.

## Exagero em três tempos
Prepara (`estica` -.10, corpo vai para o lado contrário, .1 s), estoura (`estica` .07, braços abertos, `treme` 1, .3 s), assenta (`estica` 0, pose nova). Veja `meia` no modelo.
