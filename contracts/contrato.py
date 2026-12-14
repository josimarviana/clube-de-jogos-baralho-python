"""contrato.py: o contrato comum da série no livro 3 (baralho em Python).

Mesmas cinco capacidades do motor.h (damas) e do pacote contrato (xadrez):
estado, jogadas, cópia e histórico, resultado e adaptador. E um Jogador.
O que muda aqui: vários jogadores (um só na Paciência), cartas escondidas e placar.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from enum import Enum
from typing import Protocol, runtime_checkable


# ---------- Peças de cartas ----------

class Naipe(Enum):
    PAUS = "♣"
    COPAS = "♥"
    ESPADAS = "♠"
    OUROS = "♦"


VALORES = ("A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K")


@dataclass(frozen=True)
class Carta:
    """Uma carta. Imutável: pode entrar em conjunto e ser chave de dicionário."""
    valor: str      # "A", "2", ..., "10", "J", "Q", "K", ou "*" para o coringa
    naipe: Naipe | None = None  # None só no coringa

    def __post_init__(self) -> None:
        if self.valor == "*":
            if self.naipe is not None:
                raise ValueError("coringa não tem naipe")
        elif self.valor not in VALORES or self.naipe is None:
            raise ValueError(f"carta inválida: {self.valor!r} {self.naipe!r}")

    @staticmethod
    def de_texto(texto: str) -> "Carta":
        """"7♥", "10♠", "A♣" ou "*"."""
        texto = texto.strip()
        if texto == "*":
            return Carta("*")
        for naipe in Naipe:
            if texto.endswith(naipe.value):
                return Carta(texto[: -len(naipe.value)], naipe)
        raise ValueError(f"carta malformada: {texto!r}")

    def __str__(self) -> str:
        return "*" if self.valor == "*" else f"{self.valor}{self.naipe.value}"


# ---------- Jogadas ----------

@dataclass(frozen=True)
class Jogada:
    """Uma jogada de qualquer jogo da série.

    tipo diz o que se faz ("comprar", "jogar", "descartar", "parar", "pedir",
    "trucar", "aceitar", "correr", "apostar", "baixar", "mover"...); cada jogo
    lista os seus tipos na sua Regras. cartas são as cartas envolvidas,
    origem e destino nomeiam montes da mesa ("coluna-3", "fundacao-♥", "lixo")
    e valor guarda um número quando o tipo pede (uma aposta, por exemplo).
    """
    jogador: int
    tipo: str
    cartas: tuple[Carta, ...] = ()
    origem: str = ""
    destino: str = ""
    valor: int = 0

    @staticmethod
    def de_texto(texto: str, jogador: int) -> "Jogada":
        """"jogar 7♥", "mover coluna-3 fundacao-♥ 5♠", "apostar 40", "comprar".

        Formato: tipo, depois montes (palavras com hífen) e cartas, e no fim um número opcional.
        """
        partes = texto.split()
        if not partes:
            raise ValueError("jogada vazia")
        tipo, resto = partes[0], partes[1:]
        montes = [p for p in resto if "-" in p or p in ("lixo", "monte", "mesa", "descarte")]
        numeros = [p for p in resto if p.isdigit() and p not in montes]
        cartas = tuple(Carta.de_texto(p) for p in resto if p not in montes and p not in numeros)
        if len(montes) > 2 or len(numeros) > 1:
            raise ValueError(f"jogada malformada: {texto!r}")
        return Jogada(jogador, tipo, cartas,
                      montes[0] if montes else "",
                      montes[1] if len(montes) > 1 else "",
                      int(numeros[0]) if numeros else 0)

    def __str__(self) -> str:
        partes = [self.tipo, self.origem, self.destino, *map(str, self.cartas)]
        if self.valor:
            partes.append(str(self.valor))
        return " ".join(p for p in partes if p)


class JogadaIlegal(Exception):
    """Levantada por Motor.jogar quando a jogada não é legal. Nada muda na partida."""

    def __init__(self, jogada: Jogada, motivo: str) -> None:
        super().__init__(f"jogada ilegal {jogada}: {motivo}")
        self.jogada = jogada


# ---------- O que cada jogador vê ----------

@dataclass(frozen=True)
class Visao:
    """Tudo o que um jogador pode saber agora, e nada mais."""
    jogador: int
    vez: int
    mao: tuple[Carta, ...]                       # a própria mão
    cartas_dos_outros: dict[int, int]            # jogador -> quantas cartas tem (não quais)
    mesa: dict[str, tuple[Carta | None, ...]]    # monte -> cartas visíveis; None = carta virada
    placar: dict[int, int]
    extras: dict[str, object] = field(default_factory=dict)  # o que cada jogo precisar (valor do truco, pote)


@dataclass(frozen=True)
class Situacao:
    """Resultado. Num jogo em andamento, terminou é False e vencedores fica vazio."""
    terminou: bool
    vencedores: tuple[int, ...] = ()   # um ou mais (duplas no truco); vazio + terminou = empate
    placar: dict[int, int] = field(default_factory=dict)


# ---------- Regras configuráveis ----------

@dataclass(frozen=True)
class Regras:
    """Base das regras de cada jogo. Cada jogo herda e acrescenta os seus campos."""
    nome: str
    jogadores_min: int
    jogadores_max: int
    baralhos: int = 1
    coringas: int = 0
    cartas_por_baralho: int = 52   # 40 no truco e na escopa (sem 8, 9 e 10)


# ---------- O contrato ----------

@runtime_checkable
class Motor(Protocol):
    # Estado
    def jogadores(self) -> tuple[int, ...]: ...          # (0,) na Paciência; (0, 1, 2, 3) no truco
    def vez(self) -> int: ...
    def visao(self, jogador: int) -> Visao: ...

    # Jogadas
    def jogadas_legais(self) -> list[Jogada]: ...         # do jogador da vez
    def eh_legal(self, jogada: Jogada) -> bool: ...
    def jogar(self, jogada: Jogada) -> None: ...           # JogadaIlegal se for ilegal; nada muda

    # Cópia e histórico
    def copiar(self) -> "Motor": ...
    def desfazer(self) -> None: ...                        # IndexError se o histórico estiver vazio
    @property
    def historico(self) -> tuple[Jogada, ...]: ...
    def amostrar(self, jogador: int, rng: random.Random) -> "Motor": ...
    # cópia em que as cartas que o jogador não vê foram embaralhadas entre si (a IA não trapaceia)

    # Resultado
    def situacao(self) -> Situacao: ...


@runtime_checkable
class Jogador(Protocol):
    def escolher(self, visao: Visao, jogadas: list[Jogada]) -> Jogada: ...
    # recebe só a visão e as jogadas legais; nunca recebe o motor
