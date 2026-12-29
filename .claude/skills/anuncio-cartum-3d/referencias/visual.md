# Marca, cores e personagem

Tudo fica no `projeto.json`.

## Marca
- `marca.nome`: aparece na placa quando não há logo.
- `marca.logo`: arquivo PNG na pasta do projeto, por exemplo `"logo.png"`. Fundo transparente e formato largo (perto de 2 por 1). Ela aparece no céu e na placa clara do final: use a versão para fundo claro, com um contorno creme fino para ler no céu. Sem logo, o nome é escrito com letras.
- `marca.garantia`: texto curto do letreiro, como "7 dias". Sem garantia no produto, apague a frase do roteiro e o letreiro da cena `acao`.

## Cores
- `cor1`: principal, quente ou viva. `cor2`: destaque claro. `cor3`: escura. Pintam cortina, tapete, móveis, barrado, sinais e a passagem.
- `parede`: tom claro e quente, como creme. É ela que dá a luz do vídeo; evite branco puro e cinza.

## Personagem
| Campo | Opções |
|---|---|
| `cabelo` | `chanel`, `longo`, `cachos`, `curto`, `coque`, `careca` |
| `pele`, `corCabelo` | cor em hexadecimal |
| `blusa`, `listra`, `calca`, `tenis` | cor em hexadecimal. `listra` é a barra da blusa e dos punhos |
| `oculos` | `true` ou `false` |
| `tamanho` | 1 é adulto; 0.75 parece criança |

Contraste primeiro: a blusa precisa se separar da parede. Confira na prova.

Outra pessoa na mesma cena, dentro do `cenas.py`:

```python
from blender.boneco import Boneco
amigo = Boneco(dict(cabelo="curto", blusa="#2B7F78", oculos=False))   # no começo da cena
amigo.poe(p("feliz", x=.45, giro=-.4), t, 0)                          # dentro de quadro(t, fala)
```

Com duas pessoas, ponha o `heroi` em `x=-.45` e afaste a câmera para z 5.

## Legenda
`legenda.y` é a altura em pixels (0 é o topo, 1920 é a base) e `legenda.destaque` é a cor da palavra dita.
