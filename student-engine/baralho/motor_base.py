"""motor_base.py: o que todo motor de baralho da série faz igual (pronto, vem com o livro).

Cada jogo herda de MotorBase e escreve só o que é dele:

    jogadores(), vez(), visao(j), jogadas_legais(), situacao()
    aplicar(jogada)        muda o estado (a jogada já foi conferida)
    cartas_em_jogo()       todas as cartas da partida, onde quer que estejam
    escondidas(j)          onde estão as cartas que o jogador j não vê

e, se quiser, motivo(jogada), que diz por que uma jogada é ilegal (None se é legal).

A MotorBase cuida de conferir, guardar o histórico, desfazer, copiar e amostrar.
"""
from __future__ import annotations

import random
from collections import deque
from dataclasses import is_dataclass
from enum import Enum

from contrato import Carta, Jogada, JogadaIlegal

_IMUTAVEIS = (int, str, float, bool, type(None), Carta, Enum, frozenset)


def clonar(x, memo=None):
    """Cópia profunda que não copia o que não muda (cartas, números, textos, regras)."""
    if isinstance(x, _IMUTAVEIS):
        return x
    if memo is None:
        memo = {}
    i = id(x)
    if i in memo:
        return memo[i]
    t = type(x)
    if t is list:
        r = []
        memo[i] = r
        r.extend(clonar(e, memo) for e in x)
    elif t is dict:
        r = {}
        memo[i] = r
        for k, v in x.items():
            r[k] = clonar(v, memo)
    elif t is tuple:
        r = tuple(clonar(e, memo) for e in x)
        memo[i] = r
    elif t is deque:
        r = deque(maxlen=x.maxlen)
        memo[i] = r
        r.extend(clonar(e, memo) for e in x)
    elif t is set:
        r = set(x)
        memo[i] = r
    elif is_dataclass(x) and x.__dataclass_params__.frozen:
        return x
    elif isinstance(x, random.Random):
        r = t()
        r.setstate(x.getstate())
        memo[i] = r
    else:
        r = object.__new__(t)
        memo[i] = r
        r.__dict__.update({k: clonar(v, memo) for k, v in vars(x).items()})
    return r


class MotorBase:
    """Base dos motores do livro 3: conferência, histórico, desfazer, cópia e amostra."""

    def __init__(self) -> None:
        self._hist: list[Jogada] = []
        self._antes: list[dict] = []

    # ---------- o que cada jogo escreve ----------
    def jogadores(self) -> tuple[int, ...]:
        raise NotImplementedError

    def vez(self) -> int:
        raise NotImplementedError

    def visao(self, jogador: int):
        raise NotImplementedError

    def jogadas_legais(self) -> list[Jogada]:
        raise NotImplementedError

    def situacao(self):
        raise NotImplementedError

    def aplicar(self, jogada: Jogada) -> None:
        raise NotImplementedError

    def cartas_em_jogo(self) -> list[Carta]:
        raise NotImplementedError

    def escondidas(self, jogador: int) -> list[tuple[list, list[int]]]:
        """Lista de (monte, posições) com as cartas que o jogador não vê."""
        raise NotImplementedError

    def baralho_completo(self) -> list[Carta]:
        """As cartas que a partida tem de ter, pelas regras (para conferir a conservação)."""
        from .cartas import novo_baralho
        r = self.regras
        return novo_baralho(r.cartas_por_baralho, r.baralhos, r.coringas)

    def motivo(self, jogada: Jogada) -> str | None:
        """Por que a jogada é ilegal, ou None se é legal. O padrão confere a lista."""
        if self.situacao().terminou:
            return "a partida acabou"
        if jogada.jogador != self.vez():
            return "não é a vez desse jogador"
        if jogada not in self.jogadas_legais():
            return "não está entre as jogadas legais"
        return None

    # ---------- o que a base faz por todos ----------
    def eh_legal(self, jogada: Jogada) -> bool:
        return self.motivo(jogada) is None

    def jogar(self, jogada: Jogada) -> None:
        motivo = self.motivo(jogada)
        if motivo is not None:
            raise JogadaIlegal(jogada, motivo)
        self._antes.append(self._foto())
        self.aplicar(jogada)
        self._hist.append(jogada)

    def desfazer(self) -> None:
        if not self._antes:
            raise IndexError("não há jogada para desfazer")
        foto = clonar(self._antes.pop())   # a foto pode ser dividida com cópias: restaura uma cópia dela
        self._hist.pop()
        hist, antes = self._hist, self._antes
        vars(self).clear()
        vars(self).update(foto)
        self._hist, self._antes = hist, antes

    @property
    def historico(self) -> tuple[Jogada, ...]:
        return tuple(self._hist)

    def copiar(self):
        # as fotos do histórico nunca mudam: a cópia divide as mesmas fotos com o original
        memo = {id(self._antes): list(self._antes), id(self._hist): list(self._hist)}
        return clonar(self, memo)

    def amostrar(self, jogador: int, rng: random.Random):
        """Cópia em que as cartas que o jogador não vê foram embaralhadas entre si."""
        c = self.copiar()
        lugares = c.escondidas(jogador)
        cartas = [monte[i] for monte, posicoes in lugares for i in posicoes]
        # ordena antes de embaralhar: assim a amostra não depende de onde as cartas estavam
        cartas.sort(key=str)
        rng.shuffle(cartas)
        k = 0
        for monte, posicoes in lugares:
            for i in posicoes:
                monte[i] = cartas[k]
                k += 1
        return c

    def _foto(self) -> dict:
        memo: dict = {}
        return {k: clonar(v, memo) for k, v in vars(self).items() if k not in ("_hist", "_antes")}
