# Clube de Jogos: baralho em Python

Repositório do livro **Estruturas de Dados em Python**, com o subtítulo *Aprenda estruturas de dados construindo jogos de baralho*, da série Clube de Jogos do Córrego Rico, de Josimar Viana Silva. O livro e as aulas estão em <https://cursos.corregorico.com.br>.

Você não recebe os jogos prontos. Recebe as regras, o contrato e os testes de cada aula, e constrói os jogos com as suas estruturas: lista, pilha, fila, lista ligada, árvore, hash, multiconjunto e heap.

## Os jogos

| Aulas | Jogo | Estruturas |
|---|---|---|
| 1 a 6 | 21 | lista, dicionário, custo O(n) |
| 7 a 10 | Paciência | pilha, fila, pilha de estados (desfazer) |
| 11 a 13 | Burro | lista ligada, lista circular, lista dupla |
| 14 a 18 | Cacheta | ordenação, busca binária, backtracking |
| 19 a 21 | Escopa | recursão, subconjuntos, memoização |
| 22 a 25 | Buraco | árvore de busca, multiconjunto |
| 26 a 28 | Truco | roda em duplas, comparação, máquina de estados, árvore de decisão |
| 29 a 32 | Pôquer | hash, heap, Monte Carlo |

Cada jogo tem um dicionário `REGRAS` com as variações (por exemplo, a Paciência de uma em uma carta, ou o truco paulista com vira). Os testes rodam com todas.

## O que tem aqui

| Pasta | O que é |
|---|---|
| `contracts/contrato.py` | o contrato: `Carta`, `Jogada`, `Visao`, `Situacao`, `Regras`, `Motor` e `Jogador`. Não mude este arquivo. |
| `student-engine/baralho/` | o seu código, com a aula em que cada função é escrita. O `motor_base.py` vem pronto. |
| `jogar.py` | a noite da Mesa, na aula 32: abre qualquer jogo no terminal, com a sua `mesa.py`. Vem pronto. |
| `tests/aulaNN/` | os testes pytest de cada aula |
| `examples/estados/` | estados de mesa em texto, um monte por linha |
| `assets/baralho-do-clube/` | o **Baralho do Clube**: as 52 cartas e os coringas com um conceito de programação em cada uma (♠ algoritmos, ♥ orientação a objetos, ♣ estruturas de dados, ♦ engenharia de software), em SVG, PNG e PDF para imprimir, com o catálogo `baralho.json` |
| `gui/` | a mesa do 21, da Paciência, do Burro, da Escopa, da Cacheta, do Buraco, do Truco e do Pôquer com o mouse, em Pygame, com o **seu** motor e as cartas do Baralho do Clube: veja [gui/README.md](gui/README.md) |
| `ai/` | o lugar das IAs do autor |

## Como rodar os testes

Você precisa do Python 3.12 ou mais novo e do pytest (`pip install pytest`).

```bash
python3 -m pytest tests                  # todas as aulas
python3 -m pytest tests/aula07           # só uma aula
bash tests/confere-aulas.sh              # as aulas listadas em aulas-feitas.txt
```

Os testes acham o seu código pela variável `MOTOR` (padrão: `student-engine`).

## Como jogar

Com a aula 32 feita, os seus oito jogos abrem no terminal:

```bash
python3 jogar.py                 # a lista de jogos
python3 jogar.py burro -p 4      # você e três máquinas
python3 jogar.py --noite         # a máquina joga os oito
```

Na sua vez, digite o número da jogada, `?` para um palpite ou `s` para sair.

O 21, a Paciência, o Burro, a Escopa, a Cacheta, o Buraco, o Truco e o Pôquer também abrem numa janela. O 21 precisa da aula 6; a Paciência, da aula 10; o Burro, da aula 13; a Escopa, da aula 21; a Cacheta, da aula 18; o Buraco, da aula 25; o Truco, da aula 28; o Pôquer, da aula 32:

```bash
python3 -m pip install pygame-ce
python3 gui/janela.py
python3 gui/janela.py paciencia
python3 gui/janela.py burro
python3 gui/janela.py escopa
python3 gui/janela.py cacheta
python3 gui/janela.py buraco
python3 gui/janela.py truco
python3 gui/janela.py poquer
```

## A CI

A cada push, o GitHub roda os testes de todas as aulas. Ela só fica vermelha se falhar uma aula que você marcou em `aulas-feitas.txt`.

## Licença

O código é MIT (veja `LICENSE`). Textos e imagens são CC BY 4.0, salvo o que estiver em `CREDITOS.md`.
