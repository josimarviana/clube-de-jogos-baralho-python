# A mesa na tela

O 21, a Paciência, o Burro, a Escopa, a Cacheta, o Buraco, o Truco e o Pôquer com o mouse, no motor que **você** escreveu, com as cartas do Baralho do Clube. O apêndice C do livro explica esta pasta: <https://cursos.corregorico.com.br/estruturas-dados-2/90-a-mesa-na-tela.html>.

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
| `python3 gui/janela.py burro` | abre o Burro: você, a Ana, o Bruno e a Carla |
| `python3 gui/janela.py escopa` | abre a Escopa: você e a Carla |
| `python3 gui/janela.py cacheta` | abre a Cacheta: você, a Ana e a Carla |
| `python3 gui/janela.py buraco` | abre o Buraco: você e a Carla contra o Bruno e o professor |
| `python3 gui/janela.py truco` | abre o Truco: você e a Carla contra o Bruno e o professor |
| `python3 gui/janela.py poquer` | abre o Pôquer: você, o Bruno, a Carla e o professor, cada um por si |
| `python3 gui/janela.py -s 730` | abre sempre a mesma partida |
| `python3 gui/janela.py 21 -r sapato` | o 21 com seis baralhos |
| `python3 gui/janela.py paciencia -r uma-a-uma` | compra uma carta por vez, e não três |
| `python3 gui/janela.py paciencia -r tres-voltas` | só três passagens pelo monte |
| `python3 gui/janela.py burro -r compra-uma` | quem não tem o naipe compra uma carta só |
| `python3 gui/janela.py escopa -r a-21` | a Escopa até 21 pontos, e não 15 |
| `python3 gui/janela.py cacheta -r dez-cartas` | dois jogos de três e um de quatro |
| `python3 gui/janela.py cacheta -r com-coringas` | com dois coringas no monte |
| `python3 gui/janela.py buraco -r aberto` | o lixo se pega sem condição |
| `python3 gui/janela.py truco -r paulista` | a carta virada decide as manilhas |
| `python3 gui/janela.py truco -r mao-vale-2` | a mão começa valendo 2, e não 1 |
| `python3 gui/janela.py poquer -r limite-fixo` | todo aumento é do mesmo tamanho, e a régua some |

O botão "Outro jogo" mostra a lista e troca na mesma janela.

**Laboratório sem internet:** num computador com rede e do mesmo sistema, rode `python3 -m pip download pygame-ce -d pacotes`. Leve a pasta e instale com `python3 -m pip install --no-index -f pacotes pygame-ce`.

## Os controles

Em todos os jogos, clique nos botões ou use os números do teclado.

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

No Burro:

- Clique numa carta da sua mão. As que você pode jogar ficam mais altas.
- Sem o naipe, clique no monte, ou em "Comprar". Aqui não é preciso esperar a carta chegar.
- Os outros três jogam sozinhos, uma jogada por vez. Um clique os apressa.
- "Rever a rodada" mostra outra vez tudo o que aconteceu desde a sua última jogada.

Na Escopa:

- Clique na carta da sua mão e nas que ela leva, em qualquer ordem. As que ainda combinam ficam com a borda dourada.
- Quando a captura se completa, a jogada acontece sozinha.
- Para deixar a carta na mesa, clique nela duas vezes, ou use "Deixar na mesa".
- Mudou de ideia? Clique outra vez na carta para tirá-la da escolha, ou comece por outra.
- Com as cartas em movimento, o clique só apressa.

Na Cacheta:

- Arraste as cartas da sua mão para arrumá-las. Vale a qualquer hora, também na vez das outras. "Arrumar por naipe" e "Arrumar por valor" fazem isso de uma vez.
- Clique no monte ou no lixo para comprar. A carta chega no fim da sua mão, à direita, e as outras não saem do lugar.
- Para descartar, arraste a carta até o lixo. Ou clique nela, para escolhê-la, e depois no lixo.
- Para bater, clique na carta que sobra e em "Bater". A mesa não avisa que a mão está pronta: quem diz "bati" é você. Se ainda não são três jogos, nada acontece.

No Buraco:

- Clique nas cartas da sua mão para escolhê-las. Arrastar serve para arrumá-las, como na Cacheta.
- Para comprar, clique no monte. Para pegar o lixo, escolha antes as cartas que fazem jogo com a de cima e clique no lixo, ou clique direto no jogo da sua dupla em que ela entra. No lixo aberto, basta clicar nele.
- Para abaixar um jogo novo, escolha as cartas e use "Abaixar um jogo". Para completar um jogo, clique nele com as cartas escolhidas, ou arraste até ele.
- Para descartar, arraste a carta até o lixo. A última, depois do morto, sai batendo.
- Se a jogada não vale, a mesa mostra o motivo que o **seu** motor deu.
- A partida vai até 3.000 pontos, em várias rodadas. Com as cartas em movimento, o clique na mesa só apressa.

No Truco:

- Clique numa carta para jogá-la. Para gritar, use o botão *Truco!*, antes de jogar.
- Quando pedem truco e a resposta é sua, os botões dizem o preço: *Aceitar: vale 3*, *Correr: eles +1*, ou *Seis!*. Quem responde é a pessoa sentada depois de quem gritou. Se quem gritou foi o Bruno, quem decide pela sua dupla é a Carla.
- Um botão de falar fica apagado por um instante quando a mesa para. É para um clique apressado não responder por você.
- Os três colegas são o `JogadorDoTruco` que **você** escreveu na aula 28.
- As vazas que acabaram ficam à direita, pequenas, com o nome de quem levou.
- A partida vai até 12. Com as cartas em movimento, o clique só apressa.

No Pôquer:

- Para apostar, puxe a régua com o mouse e clique em *Apostar* ou *Aumentar para*. O botão mostra o número. A ponta da direita é tudo o que você tem.
- *Pagar* diz quanto falta pôr. *Correr* só aparece quando há aposta para pagar: se você pode passar, não precisa correr.
- No fim da mão, quem não correu mostra as cartas, e as cinco que ganharam ficam com a borda dourada. Se todos correram, ninguém mostra nada.
- O último pote fica escrito no painel. "Rever a rodada" mostra outra vez como ele foi disputado.
- Os colegas comparam a chance deles com o preço de pagar, com a `chance_de_vencer` que **você** escreveu na aula 31. De vez em quando, blefam.
- Os botões também esperam o instante do Truco. Com as cartas em movimento, o clique só apressa.
- A partida acaba quando você fica sem fichas, ou com todas.

## O motor ainda não está pronto?

A mesa abre assim mesmo e diz o que falta, com a aula de cada parte. O 21 precisa das aulas 3, 5 e 6; a Paciência, das aulas 3, 7, 8 e 10; o Burro, das aulas 3 e 13; a Escopa, das aulas 3 e 19 a 21; a Cacheta, das aulas 3, 14, 17 e 18; o Buraco, das aulas 3, 14 e 25; o Truco, das aulas 3 e 26 a 28; o Pôquer, das aulas 3, 29, 31 e 32. "Nada a escrever" não quer dizer que o motor está certo: quem confere são os testes.

## O que tem aqui

| Arquivo | O que faz |
|---|---|
| `janela.py` | a janela, os botões e a mesa do 21; nenhuma regra |
| `mesa_paciencia.py`, `mesa_burro.py`, `mesa_escopa.py`, `mesa_cacheta.py`, `mesa_buraco.py`, `mesa_truco.py`, `mesa_poquer.py` | o desenho de cada jogo; nenhuma regra |
| `roteiro.py` | a fila do que ainda vai ser mostrado; não conhece o Pygame |
| `arrasto.py` | em que carta está o ponteiro e onde ela foi solta; também não conhece o Pygame |
| `rodada.py` | o que os colegas fazem entre dois cliques seus, e os colegas |
| `captura.py` | a jogada que precisa de vários cliques, a rodada da Escopa e a Carla |
| `arrumacao.py` | a ordem da sua mão, que o motor não conhece, e as duas colegas da Cacheta |
| `tentativa.py` | a jogada do Buraco que a mesa monta e o motor confere, o lugar dos jogos e os três colegas |
| `conversa.py` | as falas do Truco, quem gritou, e a hora em que a resposta começa a valer |
| `aposta.py` | a régua da aposta, o fim da mão do Pôquer, com o pote pago, e os três colegas |
| `revisao.py` | as perguntas que descobrem o que falta no motor |
| `fonte/` | a letra Inter, só com os caracteres do português |

Os testes ficam em `tests/tela/` e não abrem janela: `python3 -m pytest tests/tela`.
