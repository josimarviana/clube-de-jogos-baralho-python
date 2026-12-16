# Baralho do Clube

O baralho do livro *Estruturas de Dados em Python*, da série Clube de Jogos do Córrego Rico. São 52 cartas comuns e 2 coringas: cada carta continua valendo o mesmo no 21, na Paciência, no Truco ou no Pôquer, e ganha um conceito de programação desenhado no meio.

![As 54 cartas e o verso](folha.png)

| Naipe | Tema |
|---|---|
| ♠ espadas | algoritmos |
| ♥ copas | orientação a objetos |
| ♣ paus | estruturas de dados |
| ♦ ouros | engenharia de software |

O valor da carta indica a dificuldade: do A ao 4 é básico, do 5 ao 8 é intermediário e do 9 ao K é avançado. As figuras (J, Q, K) têm nome próprio, como a Dama do Quicksort e o Rei do Heap.

A carta é mínima: valor e naipe nos cantos, o ícone, o nome do conceito e uma frase curta. As figuras (J, Q, K) mostram o retrato espelhado com o ícone no medalhão e só o título na faixa do meio; a frase delas fica no catálogo. O trecho de código de cada carta fica no `baralho.json`, para o livro, as fichas e a mesa mostrarem quando quiserem.

## O que tem aqui

| Arquivo | O que é |
|---|---|
| `svg/` | as 54 cartas e o verso (`verso.svg`), 250 × 350, texto já convertido em contorno (abre igual em qualquer máquina) |
| `png/`, `png-2x/` | as mesmas imagens em 250 × 350 e 500 × 700, fundo transparente fora dos cantos arredondados |
| `baralho.json` | o catálogo: carta (`"7♥"`, a notação do contrato), conceito, título, frase, código, linguagem, dificuldade, aula do livro em que o conceito aparece (quando há) e arquivo |
| `baralho-do-clube.pdf` | para imprimir: A4, 9 cartas por folha em 63 × 88 mm, marcas de corte, versos espelhados para frente e verso (a capa vem com o verso em branco, para os pares baterem) |
| `carregar.py` | carrega as imagens no Pygame, pela notação do contrato |
| `fonte/` | o gerador (`gerar.py`, `icones.py`, `dados.py`), o render (`renderizar.py`) e a conferência dos trechos de código (`validar.py`) |

Arquivos de cada carta: `<valor>-<naipe>`, por exemplo `7-copas.svg`, `10-espadas.png`, `coringa-1.png` (vermelho), `coringa-2.png` (preto) e `verso.png`.

## No Pygame

```python
import sys
sys.path.insert(0, "assets/baralho-do-clube")
from carregar import carregar, catalogo

imagens = carregar(largura=120)          # depois do pygame.display.set_mode
tela.blit(imagens[str(carta)], (x, y))   # "7♥", "10♠", "*"
tela.blit(imagens["verso"], (x, y))      # carta virada
catalogo()["7♣"]["conceito"]             # "Deque"
```

`python3 assets/baralho-do-clube/carregar.py` abre uma janela com as 54 cartas.

O kit é só a pele das cartas. A `Carta` do contrato, o motor e os testes das aulas não mudam.

## Imprimir

Abra `baralho-do-clube.pdf` e imprima em tamanho real (100%, sem ajustar à página), em papel de 240 g ou mais, frente e verso virando pela borda longa. Corte pelas marcas cinzas.

## Mudar uma carta

Edite `fonte/dados.py` (conceitos, frases e código) ou `fonte/icones.py` (desenhos) e gere de novo:

```bash
pip install fonttools playwright pyyaml && python3 -m playwright install chromium
# fontes (licença OFL), em fonte/fontes/: Outfit 500, 700 e 800 e JetBrains Mono 700, de fonts.google.com
python3 fonte/validar.py                      # confere os 53 trechos de código
python3 fonte/gerar.py .                      # svg/ e baralho.json
python3 fonte/renderizar.py .                 # png/, png-2x/, folha.png e o PDF
python3 -m pytest ../../tests/kit             # o kit continua completo
```

## Licença

Arte, textos e catálogo: Josimar Viana Silva, CC BY 4.0. Código (`carregar.py` e `fonte/`): MIT. A arte é original, inspirada no estilo flat de baralhos temáticos de programação, sem logos nem ilustrações de terceiros.
