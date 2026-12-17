"""paciencia.py: a Paciência (Klondike). Regras de coluna e fundação (aula 07),
a mesa em texto e o monte de compra como fila (aula 08), mover entre colunas e fundações
e a Paciência jogável, com desfazer (aula 10)."""
from __future__ import annotations

import random
from collections import deque
from dataclasses import dataclass

from contrato import VALORES, Carta, Jogada, Naipe, Regras, Situacao, Visao
from .cartas import novo_baralho
from .motor_base import MotorBase


@dataclass(frozen=True)
class RegrasPaciencia(Regras):
    nome: str = "Paciência"
    jogadores_min: int = 1
    jogadores_max: int = 1
    compra: int = 3                 # cartas por compra: 3 ou 1
    voltas: int | None = None       # passagens pelo monte; None = ilimitadas


REGRAS = {
    "padrao": RegrasPaciencia(),
    "uma-a-uma": RegrasPaciencia(compra=1),
    "tres-voltas": RegrasPaciencia(voltas=3),
}


def numero(carta: Carta) -> int:
    """Aula 07. A vale 1, 2 a 10 pelo número, J 11, Q 12, K 13."""
    raise NotImplementedError("aula 07: escreva aqui")


def vermelha(carta: Carta) -> bool:
    """Aula 07. Copas e ouros são vermelhas."""
    raise NotImplementedError("aula 07: escreva aqui")


def pode_na_coluna(carta: Carta, coluna) -> bool:
    """Aula 07. Coluna vazia só aceita rei; senão, cor alternada e um abaixo do topo."""
    raise NotImplementedError("aula 07: escreva aqui")


def pode_na_fundacao(carta: Carta, fundacao) -> bool:
    """Aula 07. Fundação vazia só aceita ás; senão, mesmo naipe e um acima do topo."""
    raise NotImplementedError("aula 07: escreva aqui")


class MovimentoInvalido(ValueError):
    """Um movimento ou uma compra que as regras da Paciência não permitem."""


class MesaDaPaciencia:
    """Aulas 08 e 10. Sete colunas, quatro fundações, o monte (fila) e o descarte (pilha).

    colunas[i] vai de baixo para cima; as viradas[i] primeiras estão viradas para baixo.
    Montes têm nome: "coluna-1" a "coluna-7", "fundacao-♥" (uma por naipe), "monte", "descarte".
    """

    def __init__(self, regras: RegrasPaciencia = REGRAS["padrao"]) -> None:
        raise NotImplementedError("aula 08: escreva aqui")

    @staticmethod
    def de_texto(texto: str, regras: RegrasPaciencia = REGRAS["padrao"]) -> "MesaDaPaciencia":
        """Uma linha por monte: "coluna-3: 2♠ 9♦ | 7♥ 6♠" (antes da barra, viradas para baixo),
        "fundacao-♥: A♥ 2♥", "monte: ...", "descarte: ..." (do fundo para o topo)."""
        raise NotImplementedError("aula 08: escreva aqui")

    # ---------- aula 10 ----------

    def pode_mover(self, origem: str, destino: str, carta: Carta | None = None) -> bool:
        raise NotImplementedError("aula 10: escreva aqui")

    def mover(self, origem: str, destino: str, carta: Carta | None = None) -> None:
        """Move a carta (e as que estão em cima dela, numa coluna) de origem para destino.

        Sem carta, move o topo. MovimentoInvalido se as regras não deixam.
        Uma coluna que fica sem carta aberta vira a de cima.
        """
        raise NotImplementedError("aula 10: escreva aqui")

    # ---------- aula 08 ----------
    def pode_comprar(self) -> bool:
        raise NotImplementedError("aula 08: escreva aqui")

    def comprar(self) -> None:
        """Tira até `compra` cartas da frente do monte para o descarte.

        Monte vazio: o descarte volta inteiro para o monte, na mesma ordem (conta uma passagem).
        MovimentoInvalido sem monte nem descarte, ou quando as passagens acabaram.
        """
        raise NotImplementedError("aula 08: escreva aqui")

    def nas_fundacoes(self) -> int:
        raise NotImplementedError("aula 08: escreva aqui")


class Paciencia(MotorBase):
    """Aula 10. A Paciência jogável: "comprar", "mover origem destino carta" e "parar"."""

    def __init__(self, regras: RegrasPaciencia = REGRAS["padrao"], semente: int = 0,
                 mesa: MesaDaPaciencia | None = None) -> None:
        raise NotImplementedError("aula 10: escreva aqui")

    def jogadores(self):
        raise NotImplementedError("aula 10: escreva aqui")

    def vez(self):
        raise NotImplementedError("aula 10: escreva aqui")

    def visao(self, jogador):
        raise NotImplementedError("aula 10: escreva aqui")

    def jogadas_legais(self):
        raise NotImplementedError("aula 10: escreva aqui")

    def motivo(self, jogada):
        raise NotImplementedError("aula 10: escreva aqui")

    def aplicar(self, jogada):
        raise NotImplementedError("aula 10: escreva aqui")

    def situacao(self):
        raise NotImplementedError("aula 10: escreva aqui")

    def cartas_em_jogo(self):
        raise NotImplementedError("aula 10: escreva aqui")

    def escondidas(self, jogador):
        raise NotImplementedError("aula 10: escreva aqui")
