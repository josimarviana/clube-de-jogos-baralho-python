# A mesa na tela

O 21 e a Paciência com o mouse, no motor que **você** escreveu, com as cartas do Baralho do Clube. O apêndice C do livro explica esta pasta: <https://cursos.corregorico.com.br/estruturas-dados-2/90-a-mesa-na-tela.html>.

## Jogar

Na pasta do repositório:

```bash
python3 -m pip install pygame-ce
python3 gui/janela.py
```

No Windows, use `py` no lugar de `python3`. O `pygame-ce` é a continuação do Pygame mantida pela comunidade: o programa escreve `import pygame` do mesmo jeito, e ele tem pacote pronto para o Python 3.14. Se você já tem o `pygame` instalado e ele funciona, não precisa trocar. Não instale os dois juntos.

| Comando | O que faz |
|---|---|
| `python3 gui/janela.py paciencia` | abre a Paciência |
| `python3 gui/janela.py -s 730` | abre sempre a mesma partida |
| `python3 gui/janela.py 21 -r sapato` | o 21 com seis baralhos |
| `python3 gui/janela.py paciencia -r uma-a-uma` | compra uma carta por vez, e não três |
| `python3 gui/janela.py paciencia -r tres-voltas` | só três passagens pelo monte |

O botão "Jogar Paciência", ou "Jogar 21", troca de jogo na mesma janela.

**Laboratório sem internet:** num computador com rede e do mesmo sistema, rode `python3 -m pip download pygame-ce -d pacotes`. Leve a pasta e instale com `python3 -m pip install --no-index -f pacotes pygame-ce`.

## Os controles

Nos dois jogos, clique nos botões ou use os números do teclado.

No 21:

- Um clique com as cartas em movimento só as apressa. Ele não vale como jogada.
- "Rever a jogada" mostra a última outra vez, carta por carta.
- "Palpite" usa a função `palpites` da aula 32.

Na Paciência:

- Arraste a carta. Com ela vão as que estão em cima. Os lugares que aceitam a carta ficam com a borda dourada.
- Solta em qualquer outro lugar, a carta volta.
- Um clique na carta a manda para a fundação, se ela couber lá.
- Um clique no monte compra. Com o monte vazio, o descarte volta para ele.
- "Desfazer" volta uma jogada por vez, até o começo.
- Aqui o clique adiantado vale: a mesa termina de se arrumar e a jogada acontece.

## O motor ainda não está pronto?

A mesa abre assim mesmo e diz o que falta, com a aula de cada parte. O 21 precisa das aulas 3, 5 e 6; a Paciência, das aulas 3, 7, 8 e 10. "Nada a escrever" não quer dizer que o motor está certo: quem confere são os testes.

## O que tem aqui

| Arquivo | O que faz |
|---|---|
| `janela.py` | a janela, os botões e a mesa do 21; nenhuma regra |
| `mesa_paciencia.py` | o desenho da Paciência; nenhuma regra |
| `roteiro.py` | a fila do que ainda vai ser mostrado; não conhece o Pygame |
| `arrasto.py` | em que carta está o ponteiro e onde ela foi solta; também não conhece o Pygame |
| `revisao.py` | as perguntas que descobrem o que falta no motor |
| `fonte/` | a letra Inter, só com os caracteres do português |

Os testes ficam em `tests/tela/` e não abrem janela: `python3 -m pytest tests/tela`.
