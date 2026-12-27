"""poquer.py: classificar uma mão com hash (aula 29), quem está na frente e o pódio (aula 30),
a melhor de sete, a divisão do pote e Monte Carlo (aula 31) e o Pôquer jogável (aula 32).

Texas Hold'em: duas cartas fechadas para cada, flop com 3, turn e river com 1;
vale a melhor mão de 5 entre as 7. Sem limite (ou limite fixo), com pote lateral.
"""
from __future__ import annotations

import heapq
import random
from collections import Counter
from dataclasses import dataclass
from itertools import combinations

from contrato import Carta, Jogada, Regras, Situacao, Visao
from .cartas import novo_baralho
from .heap import Heap
from .motor_base import MotorBase

CATEGORIAS = ("carta alta", "par", "dois pares", "trinca", "sequência", "flush",
              "full house", "quadra", "straight flush")
NUMERO = {"2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7, "8": 8, "9": 9, "10": 10,
          "J": 11, "Q": 12, "K": 13, "A": 14}

# Quantas cartas há de cada valor, do maior grupo para o menor. Só cabem seis formas em 5 cartas.
FORMAS = {
    (4, 1): "quadra",
    (3, 2): "full house",
    (3, 1, 1): "trinca",
    (2, 2, 1): "dois pares",
    (2, 1, 1, 1): "par",
    (1, 1, 1, 1, 1): "carta alta",   # ou sequência, flush, straight flush
}


@dataclass(frozen=True)
class RegrasPoquer(Regras):
    nome: str = "Pôquer"
    jogadores_min: int = 2
    jogadores_max: int = 9
    limite: str = "sem"              # ou "fixo"
    fichas: int = 1000
    blinds: tuple[int, int] = (10, 20)
    apostas_por_rodada: int = 4      # só no limite fixo: aposta e três aumentos


REGRAS = {
    "padrao": RegrasPoquer(),
    "limite-fixo": RegrasPoquer(limite="fixo"),
}


# ---------- aula 29 ----------
def chave_da_mao(mao: list[Carta]) -> tuple[tuple[int, ...], bool]:
    """Aula 29. O que importa numa mão de 5 cartas: (os números do maior para o menor,
    é tudo do mesmo naipe?). Não depende da ordem das cartas nem de qual é o naipe.

    ValueError se a mão não tem 5 cartas diferentes ou tem coringa."""
    raise NotImplementedError("aula 29: escreva aqui")


def forma(numeros) -> tuple[int, ...]:
    """Aula 29. Quantas cartas há de cada valor, do maior grupo para o menor:
    (7, 7, 7, 2, 2) tem a forma (3, 2)."""
    raise NotImplementedError("aula 29: escreva aqui")


def alto_da_sequencia(numeros) -> int | None:
    """Aula 29. A carta mais alta, se os 5 números são seguidos; senão, None.
    O ás também vale 1: em A 2 3 4 5, a mais alta é o 5. Não dá a volta (Q K A 2 3)."""
    raise NotImplementedError("aula 29: escreva aqui")


def classificar(mao: list[Carta]) -> tuple[int, ...]:
    """Aula 29. (categoria, desempates...) de uma mão de 5 cartas; maior é melhor.

    A categoria é o índice em CATEGORIAS. Os desempates são os números, do maior grupo para
    o menor e, no mesmo tamanho, do maior para o menor: 7 7 7 2 2 é (6, 7, 2). Na sequência,
    só a carta mais alta. ValueError como em chave_da_mao."""
    raise NotImplementedError("aula 29: escreva aqui")


def nome_da_mao(mao: list[Carta]) -> str:
    """Aula 29. O nome da categoria: "par", "full house"..."""
    raise NotImplementedError("aula 29: escreva aqui")


# ---------- aula 30 ----------
class RankingDaMesa:
    """Aula 30. Quem está na frente agora, com gente entrando e saindo o tempo todo.

    Usa o Heap do heap.py. Quem corre só é riscado de um dicionário: a mão antiga fica no heap
    e é jogada fora quando chega ao topo. Entrar e correr não podem percorrer a mesa inteira."""

    def __init__(self) -> None:
        raise NotImplementedError("aula 30: escreva aqui")

    def __len__(self) -> int:
        """Quantas pessoas estão na mesa."""
        raise NotImplementedError("aula 30: escreva aqui")

    def entrar(self, nome: str, mao: list[Carta]) -> None:
        """A pessoa entra com esta mão. Se já estava na mesa, vale só a mão nova.
        ValueError como em classificar, e a mesa não muda."""
        raise NotImplementedError("aula 30: escreva aqui")

    def correr(self, nome: str) -> None:
        """A pessoa sai da mesa. KeyError se ela não estava."""
        raise NotImplementedError("aula 30: escreva aqui")

    def lider(self) -> str:
        """Quem tem a melhor mão entre os que estão na mesa; no empate, quem entrou antes.
        Ninguém sai por causa da pergunta. HeapVazio se a mesa está vazia."""
        raise NotImplementedError("aula 30: escreva aqui")


def os_melhores(chegadas, k: int) -> list[str]:
    """Aula 30. Os nomes das k melhores mãos, da melhor para a pior; no empate, a que chegou antes.

    chegadas dá pares (nome, mão), um de cada vez, e pode ser um gerador: guarde no máximo k + 1
    mãos. Se há menos de k, devolve todas. ValueError se k é negativo."""
    raise NotImplementedError("aula 30: escreva aqui")


# ---------- aula 31 ----------
def comparar_maos(a: list[Carta], b: list[Carta]) -> int:
    """Aula 31. 1 se a mão a vence, -1 se b vence, 0 se empatam."""
    raise NotImplementedError("aula 31: escreva aqui")


def melhor_mao(cartas: list[Carta]) -> tuple[tuple[int, ...], tuple[Carta, ...]]:
    """Aula 31. A melhor mão de 5 entre 5 a 7 cartas: (classificação, as cinco)."""
    raise NotImplementedError("aula 31: escreva aqui")


def dividir_pote(pote: int, vencedores: int) -> list[int]:
    """Aula 31. Divide o pote igualmente; as fichas que sobram vão, uma a uma, aos primeiros."""
    raise NotImplementedError("aula 31: escreva aqui")


def chance_de_vencer(mao: list[Carta], mesa: list[Carta], rivais: int,
                     rng: random.Random, amostras: int = 1000) -> float:
    """Aula 31. Monte Carlo: a chance, de 0 a 1, de a mão de 2 cartas ganhar de `rivais` pessoas.

    mesa tem de 0 a 5 cartas abertas. Em cada amostra, sorteie com o rng, sem repetir e só entre as
    cartas que a pessoa não vê, o resto da mesa e as duas cartas de cada rival. No empate, conta a
    parte dela no pote: 1/2 entre dois, 1/3 entre três.
    ValueError se a mão não tem 2 cartas, a mesa tem mais de 5, alguma se repete, não há rival,
    há rivais demais para o baralho ou amostras < 1."""
    raise NotImplementedError("aula 31: escreva aqui")


def chance_exata(mao: list[Carta], mesa: list[Carta]) -> float:
    """Aula 31. A mesma chance contra um rival, sem sorteio: passa por todas as mesas e todos os pares.

    Com as 5 cartas abertas são 990 casos; com 4, 45.540. Com menos, não acaba a tempo.
    ValueError como em chance_de_vencer."""
    raise NotImplementedError("aula 31: escreva aqui")


def margem(amostras: int) -> float:
    """Aula 31. Quanto a estimativa pode errar, para mais ou para menos, em pelo menos 95 de cada 100 vezes:
    1 / raiz de amostras. ValueError se amostras < 1."""
    raise NotImplementedError("aula 31: escreva aqui")


# ---------- aula 32 ----------
def potes(investido: list[int], ativos: list[int]) -> list[tuple[int, list[int]]]:
    """Aula 32. O pote em camadas: (fichas, quem disputa), da camada mais baixa para a mais alta.

    investido: quanto cada cadeira pôs na mão, contando quem correu; ativos: as que não correram.
    Cada valor diferente em investido fecha uma camada, e só disputa quem pôs até ali. Se ninguém
    ativo chegou a uma camada, ela volta para quem a pôs. A soma das camadas é a soma de investido.
    Não junta camadas com os mesmos nomes."""
    raise NotImplementedError("aula 32: escreva aqui")


class Poquer(MotorBase):
    """Aula 32. Texas Hold'em. Jogadas: "correr", "passar", "pagar" e "apostar N",
    em que N é até quanto vai a aposta do jogador nesta rodada (apostar ou aumentar).

    jogadas_legais traz o aumento mínimo, o dobro dele e tudo (all-in); qualquer N entre o
    mínimo e tudo é legal no sem limite. Placar: as fichas de cada jogador (a soma não muda).
    Simplificação: um all-in que não chega ao aumento mínimo também reabre as apostas.

    Os testes olham e montam estes atributos: fichas, investido (na mão) e apostado (na rodada),
    um número por cadeira; ativo, um bool por cadeira; maos, uma lista por cadeira; mesa e monte;
    fase (0 a 3, a posição em FASES); botao; maior (a aposta a igualar); e faltam, o conjunto de
    quem ainda deve uma resposta nesta rodada. A mão paga, a seguinte já começa."""

    FASES = ("pre-flop", "flop", "turn", "river")

    def __init__(self, regras: RegrasPoquer = REGRAS["padrao"], semente: int = 0,
                 jogadores: int = 2) -> None:
        raise NotImplementedError("aula 32: escreva aqui")

    # ---------- mão ----------


    # ---------- contrato ----------
    def jogadores(self):
        raise NotImplementedError("aula 32: escreva aqui")

    def vez(self):
        raise NotImplementedError("aula 32: escreva aqui")

    def visao(self, jogador):
        raise NotImplementedError("aula 32: escreva aqui")

    def jogadas_legais(self):
        raise NotImplementedError("aula 32: escreva aqui")

    def motivo(self, jogada):
        raise NotImplementedError("aula 32: escreva aqui")

    def aplicar(self, jogada):
        raise NotImplementedError("aula 32: escreva aqui")

    def situacao(self):
        raise NotImplementedError("aula 32: escreva aqui")

    def cartas_em_jogo(self):
        raise NotImplementedError("aula 32: escreva aqui")

    def escondidas(self, jogador):
        raise NotImplementedError("aula 32: escreva aqui")
