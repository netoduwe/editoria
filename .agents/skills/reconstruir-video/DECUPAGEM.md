# Decupagem para reconstrução (formato que o motor lê)

Quem tem visão multimodal assiste a referência em câmera lenta e preenche uma ficha por plano. O editor transforma cada ficha numa cena do `plano.json`. Sem ficha, não se reconstrói.

## Como assistir
- Extraia de 6 a 10 quadros por segundo em cada troca de plano: `ffmpeg -ss INI -t DUR -i ref.mp4 -vf "fps=8,scale=480:-1,tile=4x4" folha.jpg`.
- Anote o **segundo exato** de cada evento (entrada de palavra, início e fim do movimento de câmera, troca de plano).

## Ficha por plano
```json
{
  "plano": 1, "ini": 0.0, "fim": 3.34, "fala": "What if Claude could make videos like mine?",
  "cenario": "papel de parede de dunas lilás (tela cheia) que é a tela de um MacBook preto numa mesa de madeira em frente a janela com mar",
  "camadas": ["foto do notebook com a tela recortada", "desktop macOS: barra de menus em alemão, dock, janela escura do app"],
  "camera": [
    {"t": 0.0, "evento": "dentro da tela, quase parada", "zoom": 2.3, "foco": "centro da tela"},
    {"t": 1.2, "evento": "recua rápido revelando o notebook, desfoque de movimento", "zoom": 1.1, "dur": 0.35},
    {"t": 2.1, "evento": "mergulho inclinado no campo de prompt, canto esquerdo", "zoom": 7, "rotacao": {"x": 16, "y": -14, "z": -5}, "dur": 0.45, "depois": "segue o cursor enquanto digita"}
  ],
  "texto": [
    {"t": 0.0, "texto": "What if", "onde": "centro, branco 84 px", "entrada": "desfoque para nítido", "saida": "some com o recuo", "extra": "reticências aparecem uma a uma"},
    {"t": 2.2, "texto": "could make videos like mine", "onde": "dentro do campo de prompt", "entrada": "digitado na velocidade da fala"}
  ],
  "transicao_saida": {"tipo": "chicote | zoom | recua | giro | mergulho | corte", "dur": 0.2, "direcao": "esquerda"},
  "detalhes": ["cursor piscando", "dock com ícones reais", "barra de menus com relógio"],
  "assets": ["foto: MacBook preto na mesa com tela verde", "foto: dunas lilás"]
}
```

## Equivalência com o motor
| ficha | plano.json |
|---|---|
| tela vira aparelho e a câmera recua/mergulha | `desktop` (tela → notebook → janela → prompt) ou `moldura` (`recuo`, `mergulho`) |
| `camera.zoom/rotacao` do mergulho | `zoomFinal`, `inclX`, `inclY`, `inclZ`; tempos `recuaEm`, `janelaEm`, `mergulhaEm` |
| texto que entra e sai | palavras da fala (sincronia automática); `porBloco` controla quantas ficam juntas |
| `transicao_saida` | `entrada` da cena seguinte |
| comentários, teclado e reel no topo | `celular`: `meu`, `comentarios`, `digita`, `tecladoEm`, `reel`, `fala` |
| asset que falta | foto com tela verde (#00FF00) → `scripts/tela_verde.py` |
| efeito que nenhuma cena faz | o editor cria um tipo novo em `motor/engine.html` |

## Regra de entrega
Toda versão sai com `lado_a_lado.mp4` (referência à esquerda) e passa por quem fez a ficha antes de ir para o aluno. Se a reprovação apontar um plano, refaça a ficha daquele plano, não só o código.
