# Marca, cores e personagem

Tudo fica no `projeto.json`.

## Marca
- `marca.nome`: aparece na placa quando não há logo.
- `marca.logo`: arquivo PNG na pasta do projeto, por exemplo `"logo.png"`. A placa tem fundo claro: use a versão da logo para fundo claro, larga (perto de 2 por 1).
- `marca.garantia`: texto curto do letreiro, como "7 dias". Sem garantia no produto, apague a frase do roteiro e o letreiro da cena `acao`.

## Cores
- `cor1`: principal. `cor2`: destaque. `cor3`: escura. Aparecem nas passagens, placas, móveis e palco.
- `parede1` e `parede2`: paredes do quarto e da sala. Prefira tons médios e claros.

## Personagem
| Campo | Opções |
|---|---|
| `cabelo` | `cachos`, `curto`, `coque`, `longo`, `careca` |
| `pele`, `corCabelo` | cor em hexadecimal |
| `blusa`, `listra`, `calca`, `chinelo` | cor em hexadecimal. Blusa lisa: mesma cor em `blusa` e `listra` |
| `oculos`, `brinco` | `true` ou `false` |
| `tamanho` | 1 é adulto; 0.75 parece criança |

Contraste primeiro: a blusa precisa se separar da parede. Confira na prova.

Outra pessoa na mesma cena, dentro do `cenas.js`:

```js
const amigo = c.boneco({ cabelo: 'curto', blusa: '#2B7F78', oculos: false });
// dentro de quadro(t, fala):
amigo.poe(c.atua(t, [[-9, { ...R.feliz, x: .45, giro: -.4 }]]), t, 0);
```

Com duas pessoas, ponha o `heroi` em `x: -.45` e afaste a câmera para z 5.

## Legenda
`legenda.y` é a altura em pixels (0 é o topo, 1920 é a base) e `legenda.destaque` é a cor da palavra dita.
