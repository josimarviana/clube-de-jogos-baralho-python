"""buraco.py: pontos, canastras e o Buraco jogável (aula 25).

Quatro jogadores em duplas (0 e 2 contra 1 e 3), dois baralhos com quatro coringas,
11 cartas para cada e dois mortos de 11. Jogos de 3 ou mais: sequência do mesmo naipe
ou trinca; o 2 e o coringa servem de curinga, no máximo um por jogo. Canastra é jogo
de 7 ou mais: limpa (sem curinga) ou suja. Para bater, a dupla precisa ter pego o morto
e ter uma canastra limpa. No lixo fechado, só se pega o lixo usando a carta de cima num
jogo na hora.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from itertools import combinations

from contrato import VALORES, Carta, Jogada, Regras, Situacao, Visao
from .cartas import novo_baralho
from .motor_base import MotorBase
from .ordenacao import chave_da_carta

PONTOS_PADRAO = (("A", 15), ("2", 10), ("3", 5), ("4", 5), ("5", 5), ("6", 5), ("7", 5),
                 ("8", 10), ("9", 10), ("10", 10), ("J", 10), ("Q", 10), ("K", 10), ("*", 20))


@dataclass(frozen=True)
class RegrasBuraco(Regras):
    nome: str = "Buraco"
    jogadores_min: int = 4
    jogadores_max: int = 4
    baralhos: int = 2
    coringas: int = 4
    cartas_na_mao: int = 11
    lixo: str = "fechado"               # ou "aberto"
    meta: int = 3000
    pontos_das_cartas: tuple[tuple[str, int], ...] = PONTOS_PADRAO
    canastra_limpa: int = 200
    canastra_suja: int = 100
    batida: int = 100
    morto_nao_pego: int = -100


REGRAS = {
    "padrao": RegrasBuraco(),
    "aberto": RegrasBuraco(lixo="aberto"),
}


def pontos_da_carta(carta: Carta, regras: RegrasBuraco = REGRAS["padrao"]) -> int:
    """Aula 25. O valor está nas regras. O 2 vale o mesmo, faça ele de 2 ou de curinga."""
    raise NotImplementedError("aula 25: escreva aqui")


def avaliar_jogo(cartas: list[Carta]) -> tuple[bool, bool]:
    """Aula 25. (é jogo?, é limpo?). Jogo: 3 ou mais cartas em trinca do mesmo valor, ou em
    sequência do mesmo naipe (até 13; o ás vale antes do 2 ou depois do K), com no máximo um
    curinga (2 ou coringa). Um 2 no lugar dele, na sequência do seu naipe, não é curinga.
    A ordem das cartas na lista não importa, e a lista recebida não muda."""
    raise NotImplementedError("aula 25: escreva aqui")


def eh_canastra(cartas: list[Carta]) -> bool:
    """Aula 25. Um jogo de 7 cartas ou mais."""
    raise NotImplementedError("aula 25: escreva aqui")


def pontos_do_jogo(cartas: list[Carta], regras: RegrasBuraco = REGRAS["padrao"]) -> int:
    """Aula 25. Pontos das cartas do jogo, mais 200 da canastra limpa ou 100 da suja."""
    raise NotImplementedError("aula 25: escreva aqui")


def dupla(jogador: int) -> int:
    """Aula 25. 0 para os jogadores 0 e 2; 1 para o 1 e o 3."""
    raise NotImplementedError("aula 25: escreva aqui")


class Buraco(MotorBase):
    """Aula 25. Jogadas:
    "comprar monte"; "comprar lixo" (aberto); no fechado, "comprar lixo" com as cartas da mão
    que fazem jogo com a de cima, ou com destino "jogo-D-K" (a de cima vai para o jogo K da dupla D);
    "baixar" com as cartas de um jogo novo; "acrescentar" cartas a um jogo da dupla ("jogo-D-K");
    "descartar X"; e "bater X" (o último descarte, com morto pego e canastra limpa).

    jogadas_legais lista jogos novos de três cartas e acréscimos de uma carta; jogos maiores
    baixados de uma vez também são legais (eh_legal confere qualquer um).
    O placar é por dupla: {0: dupla 0 e 2, 1: dupla 1 e 3}.

    Os testes olham e montam estes atributos: monte e lixo (listas; a carta de cima é a última),
    maos (uma lista por jogador), mortos (uma lista com os que ninguém pegou), jogos (por dupla,
    uma lista de jogos), pegou_morto (por dupla), fase ("comprar" ou "baixar"), placar (por dupla),
    rodada (a primeira é 0, e o jogador 0 começa) e bateu (a dupla que bateu, ou None).
    """

    def __init__(self, regras: RegrasBuraco = REGRAS["padrao"], semente: int = 0) -> None:
        raise NotImplementedError("aula 25: escreva aqui")


    # ---------- estado ----------
    def jogadores(self):
        raise NotImplementedError("aula 25: escreva aqui")

    def vez(self):
        raise NotImplementedError("aula 25: escreva aqui")

    def visao(self, jogador):
        raise NotImplementedError("aula 25: escreva aqui")


    # ---------- jogadas ----------
    def jogadas_legais(self):
        raise NotImplementedError("aula 25: escreva aqui")

    def motivo(self, jogada):
        raise NotImplementedError("aula 25: escreva aqui")

    def aplicar(self, jogada):
        raise NotImplementedError("aula 25: escreva aqui")

    def pontos_da_rodada(self) -> list[int]:
        """Por dupla: jogos baixados (com as canastras), batida, menos as cartas na mão
        e menos 100 de quem não pegou o morto."""
        raise NotImplementedError("aula 25: escreva aqui")

    def situacao(self):
        raise NotImplementedError("aula 25: escreva aqui")

    def cartas_em_jogo(self):
        raise NotImplementedError("aula 25: escreva aqui")

    def escondidas(self, jogador):
        raise NotImplementedError("aula 25: escreva aqui")
