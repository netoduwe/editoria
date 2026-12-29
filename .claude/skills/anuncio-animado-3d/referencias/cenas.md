# Como escrever cenas

O `cenas.js` do projeto exporta uma função por `id` do roteiro. O jeito mais rápido é copiar a cena do modelo mais parecida e trocar poses e objetos.

```js
const k = (em, pos, alvo, fov = 37) => ({ em, pos, alvo, lente: [fov] });

export default {
  cozinha(c) {
    const { heroi, CARAS: R, pecas: P } = c;
    const abre = c.w('panela', .4);                    // instante em que "panela" é dita
    const aviso = c.poe(P.letreiro('Ops!', c.cores.cor2, .36), 0, 1.98, .3);
    return {
      cenario: 'sala',
      camera: [k(c.de, [.5, 1.2, 4.6], [0, 1.05, .3]), k(c.ate, [.2, 1.2, 4.2], [0, 1.08, .3])],
      quadro(t, fala) {
        heroi.poe(c.atua(t, [
          [-9, { ...R.calma, z: .3, giro: .3 }],       // pose inicial
          [abre - .1, { ...R.susto, maoE: [-.4, 1.1, .2], maoD: [.4, 1.1, .2] }, .45],
        ]), t, fala);
        aviso.scale.setScalar(Math.max(.001, c.salto(t, abre)));
      },
      sons: [[abre, 'pop']],
    };
  },
};
```

## O que a cena devolve
- `cenario`: `'quarto'`, `'sala'`, `'fora'` ou `'palco'`. Pode ser função de `t` para trocar no meio.
- `camera`: lista de `{ em, pos, alvo, lente: [ângulo] }`. O programa suaviza o caminho.
- `quadro(t, fala)`: desenha o instante `t`. `fala` (0 a 1) mexe a boca; passe 0 se o personagem estiver calado.
- `sons`: `[instante, nome, volume]`. Nomes: `pop`, `plim`, `certo`, `toque`, `travou`, `pano`, `passo`, `peso`, `brilho`, `ar`.
- Opcionais: `clima(t)` com `{ luz, frio }`, `tremor(t)`, `lente` (desfoque de fundo, 0 a .04), `foco(t)`, `semHeroi: true`, `fala: false`.

O quadro precisa depender só de `t`. Não use `Math.random()` nem relógio: use `c.dado(semente)`, `c.onda` e `c.vento`.

## O que vem em `c`
- **Tempo:** `de`, `ate`, `dur`, `w(palavra, reserva, fim?)`. Se a palavra não existir, vale a fração `reserva` da cena.
- **Objetos:** `poe(objeto, x, y, z, giro, escala)` coloca na cena; `segura(objeto, 'D', posição, rotação)` prende na mão, chamado em `quadro` depois de `heroi.poe`.
- **Personagem:** `heroi`, `boneco(opções)`, `atua(t, poses)`, `CARAS`, `heroi.noMundo('lombar' | 'peito' | 'topo')`.
- **Movimento:** `passo(t, início, duração)` vai de 0 a 1 suave; `salto` faz o mesmo com mola; `mix`, `prende`, `onda`, `vento`.
- **Marca:** `cores`, `marca`, `logo`. `T` é o Three.js, para criar objeto novo.

## Poses
Cada item é `[instante, o que muda, duração]`. O que não for citado continua como estava. Medidas em metros, ângulos em radianos.

| Campo | Efeito |
|---|---|
| `x`, `y`, `z`, `giro` | lugar no chão, altura e para onde o corpo aponta |
| `quadril`, `qx`, `qz` | altura do quadril (.64 em pé, .53 agachando) e deslocamento |
| `inclina`, `lado`, `reto` | tronco para a frente, para o lado, e quanto a coluna fica reta |
| `cabX`, `cabY`, `cabZ` | cabeça para baixo, para o lado e tombada |
| `maoE`, `maoD`, `punho`, `abre` | mãos `[x, y, z]`, giro do punho e abertura dos cotovelos |
| `peE`, `peD`, `peInc` | pés `[x, y, z]` e inclinação |
| `rosto` | `olho`, `px`, `py` (olhar), `sobra` (sobrancelha), `brava`, `sorriso`, `boca`, `redondo`, `cora`, `suor`, `dente` |

Mãos e pés são relativos ao personagem. Braço alcança cerca de meio metro.

`CARAS`: `calma`, `feliz`, `riso`, `susto`, `dor`, `medo`, `triste`, `duvida`, `cansada`, `foco`, `alivio`.

## Objetos em `c.pecas`
- **Casa:** `cama`, `sofa`, `cadeira`, `tapetinho`, `vaso`, `janela`, `quadro`, `abajur`, `galao`, `meia`.
- **Movimento:** `haltere`, `kettlebell`, `videozinho(cor, pose)`. Poses: `alonga`, `gato`, `ponte`, `gira`, `senta`, `joelho`.
- **Fora:** `arvore`, `nuvem`.
- **Comunicação:** `celular`, `cartao(largura, altura, desenha)`, `letreiro(texto, cor, altura)`, `seta`, `confete`, `dor`.

`cartao` serve para quase tudo: tela, placa, calendário, embalagem. `desenha(ctx, largura, altura)` é um canvas comum. Para animar o desenho, chame `objeto.refaz(novaFuncao)`.

Objeto que não existe: monte com `P.grupo(P.bloco(largura, altura, profundidade, cor, x, y, z), ...)`.

## Enquadramento
- Corpo inteiro: câmera em z 4.2 a 4.7, alvo em y .85 a .95.
- Meio corpo: z 3 a 3.4, alvo em y 1.1.
- Letreiro acima da cabeça: y perto de 2, câmera em z 4.2 a 4.6 e alvo em y 1.05. Placa mais alta (y 2.5) pede câmera em z 5.3 e alvo em y 1.3.
- Duas pessoas: uma em x -.45, outra em x .45, câmera em z 5.
- Um movimento de câmera por cena, lento.
