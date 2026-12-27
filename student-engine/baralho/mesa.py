"""mesa.py: a noite da Mesa (aula 32). Um programa só para os oito jogos.

Nenhuma função daqui pergunta que jogo é: todas usam só o contrato.
"""
from __future__ import annotations

import random

from contrato import Jogada, Jogador, Motor, Situacao, Visao
from . import buraco, burro, cacheta, escopa, paciencia, poquer, truco, vinte_e_um

# A lista da noite: nome -> (a classe, as regras). Um jogo novo é uma linha a mais.
JOGOS = {
    "21": (vinte_e_um.VinteEUm, vinte_e_um.REGRAS),
    "paciencia": (paciencia.Paciencia, paciencia.REGRAS),
    "burro": (burro.Burro, burro.REGRAS),
    "cacheta": (cacheta.Cacheta, cacheta.REGRAS),
    "escopa": (escopa.Escopa, escopa.REGRAS),
    "buraco": (buraco.Buraco, buraco.REGRAS),
    "truco": (truco.Truco, truco.REGRAS),
    "poquer": (poquer.Poquer, poquer.REGRAS),
}


def abrir(nome: str, semente: int = 0, regra: str = "padrao", pessoas: int | None = None) -> Motor:
    """Aula 32. Uma partida nova do jogo com esse nome em JOGOS.

    pessoas: quantas jogam; None é o mínimo do jogo. Quem sabe os limites são as regras
    (jogadores_min e jogadores_max). Só passe `jogadores` à classe se os dois forem diferentes:
    os jogos de número fixo não recebem esse argumento.
    ValueError se o jogo ou a regra não existe (a mensagem lista os que existem) ou se o
    número de pessoas não serve."""
    raise NotImplementedError("aula 32: escreva aqui")


class Sorteado:
    """Aula 32. Um Jogador que serve para qualquer jogo: escolhe ao acaso, com o rng recebido."""

    def __init__(self, rng: random.Random) -> None:
        raise NotImplementedError("aula 32: escreva aqui")

    def escolher(self, visao: Visao, jogadas: list[Jogada]) -> Jogada:
        raise NotImplementedError("aula 32: escreva aqui")


def conduzir(motor: Motor, jogadores: dict[int, Jogador], limite: int | None = None,
             ao_jogar=None) -> Situacao:
    """Aula 32. Leva a partida até o fim, de onde ela está, e devolve a situação.

    jogadores: cadeira -> Jogador. Cada um recebe a visão dele e as jogadas legais, nunca o motor.
    limite: quantas jogadas, no máximo, esta chamada faz (None: sem limite).
    ao_jogar(jogada, motor): se vier, é chamada depois de cada jogada (para a tela).
    ValueError, antes de qualquer jogada, se falta alguém numa cadeira. Se um Jogador escolhe uma
    jogada ilegal, a JogadaIlegal sobe para quem chamou."""
    raise NotImplementedError("aula 32: escreva aqui")


def resultado(situacao: Situacao, nomes: dict) -> str:
    """Aula 32. A frase do telão: "em andamento", "ninguém venceu", "venceu Ana" ou
    "venceram Ana, Bruno e Carla". nomes: cadeira -> nome (e "banca" -> "a banca",
    no 21); quem não está nele aparece como o jogo o chama. Quem sabe o vencedor é a situação: o placar não entra nesta conta."""
    raise NotImplementedError("aula 32: escreva aqui")


def mostrar(visao: Visao, nomes: dict[int, str]) -> str:
    """Aula 32. A mesa em texto, do jeito que UMA pessoa a vê. Uma linha para cada coisa, nesta ordem:

    "monte: 28 viradas"            cada monte: as viradas são contadas; as abertas, escritas;
    "banca: 7♥ + 1 virada"         com as duas, primeiro as abertas; o vazio mostra "-"
    "Bruno: 5 cartas"              cada uma das outras pessoas ("1 carta" no singular)
    "sua mão: A♠ 10♥"              só se a visão tem mão"""
    raise NotImplementedError("aula 32: escreva aqui")


def palpites(motor: Motor, rng: random.Random, amostras: int = 50,
             limite: int = 300) -> list[tuple[float, Jogada]]:
    """Aula 32. Monte Carlo para qualquer jogo: (chance, jogada) de cada jogada legal de quem
    tem a vez, da maior chance para a menor; no empate, na ordem de jogadas_legais.

    Em cada amostra: embaralhe o que a pessoa não vê (amostrar), copie, faça a jogada e leve a
    cópia até o fim com todas as cadeiras no Sorteado, por no máximo `limite` jogadas.
    Vale 1 se ela está entre os vencedores, 1/2 se ninguém venceu ou se o limite chegou, 0 se perdeu.
    A partida recebida não muda. Lista vazia se ela já acabou. ValueError se amostras < 1."""
    raise NotImplementedError("aula 32: escreva aqui")
