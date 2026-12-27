"""truco.py: a roda em duplas e a visão de cada um (aula 26), o comparador com manilha e quem
leva a vaza e a mão (aula 27), a máquina de estados das apostas, a árvore de decisão e o Truco (aula 28).

Padrão: truco mineiro, quatro jogadores em duplas (0 e 2 contra 1 e 3), baralho de 40,
manilhas fixas (4♣ zap, 7♥ copas, A♠ espadilha, 7♦ pica-fumo), a mão vale 1 tento,
truco 3, seis 6, nove 9 e doze 12, jogo a 12, mão de 11 e mão de ferro.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, replace

from contrato import Carta, Jogada, Naipe, Regras, Situacao, Visao
from .cartas import novo_baralho
from .motor_base import MotorBase

ORDEM_COMUM = ("4", "5", "6", "7", "Q", "J", "K", "A", "2", "3")     # da menor para a maior
MANILHAS_FIXAS = (Carta("7", Naipe.OUROS), Carta("A", Naipe.ESPADAS),
                  Carta("7", Naipe.COPAS), Carta("4", Naipe.PAUS))   # pica-fumo, espadilha, copas, zap
NAIPES_DA_VIRA = (Naipe.OUROS, Naipe.ESPADAS, Naipe.COPAS, Naipe.PAUS)  # do mais fraco ao zap


@dataclass(frozen=True)
class RegrasTruco(Regras):
    nome: str = "Truco"
    jogadores_min: int = 4
    jogadores_max: int = 4
    cartas_por_baralho: int = 40
    manilha: str = "fixa"            # ou "vira" (paulista)
    pontos_por_mao: int = 1
    mao_de: int = 11                 # placar da mão de 11 (10 quando a mão vale 2)
    valor_mao_de: int = 3            # quanto vale a mão de 11 que a dupla aceita jogar
    escada: tuple[int, ...] = (3, 6, 9, 12)
    meta: int = 12

    def __post_init__(self) -> None:
        """Um dado também tem erro de digitação: melhor recusar aqui do que no meio da partida."""
        if self.manilha not in ("fixa", "vira"):
            raise ValueError(f"manilha é 'fixa' ou 'vira', e não {self.manilha!r}")


REGRAS = {
    "padrao": RegrasTruco(),
    "mao-vale-2": RegrasTruco(pontos_por_mao=2, mao_de=10),
    "paulista": RegrasTruco(manilha="vira"),
}


# ---------- aula 26 ----------
def dupla(jogador: int) -> int:
    """Aula 26. Jogadores 0 e 2 são a dupla 0; 1 e 3, a dupla 1."""
    raise NotImplementedError("aula 26: escreva aqui")


def parceiro(jogador: int) -> int:
    """Aula 26. Quem está do outro lado da mesa."""
    raise NotImplementedError("aula 26: escreva aqui")


class ForaDeHora(ValueError):
    """Uma carta a mais na vaza, ou uma vaza fechada antes da quarta carta."""


class RodaDoTruco:
    """Aula 26. De quem é a vez: três perguntas, cada uma com a sua resposta.

    comeca   quem começa a mão: só muda em nova_mao, e anda uma cadeira
    sai      quem sai nesta vaza: na primeira é quem começa a mão; depois, quem ganhou a anterior
    jogaram  quantos já jogaram nesta vaza (0 a 4)

    A vez não fica guardada: ela sai de sai e de jogaram."""

    def __init__(self, comeca: int = 0) -> None:
        raise NotImplementedError("aula 26: escreva aqui")

    @property
    def vez(self) -> int | None:
        """Quem joga agora, ou None quando os quatro já jogaram e a vaza espera o resultado."""
        raise NotImplementedError("aula 26: escreva aqui")

    @property
    def pe(self) -> int:
        """O pé: quem joga por último na primeira vaza, a cadeira antes de quem começa."""
        raise NotImplementedError("aula 26: escreva aqui")

    def ordem(self) -> tuple[int, ...]:
        """Os quatro, na ordem em que jogam nesta vaza."""
        raise NotImplementedError("aula 26: escreva aqui")

    def jogou(self) -> None:
        """Quem tinha a vez pôs uma carta. ForaDeHora se os quatro já jogaram."""
        raise NotImplementedError("aula 26: escreva aqui")

    def fechar_vaza(self, ganhou: int | None) -> None:
        """Quem levou a vaza sai na próxima; com None (empate), sai de novo quem saiu nesta.

        ForaDeHora se falta alguém jogar; ValueError se ganhou não é um jogador (0 a 3)."""
        raise NotImplementedError("aula 26: escreva aqui")

    def nova_mao(self) -> None:
        """Começa a mão quem está depois de quem começou a anterior, não importa quem ganhou.

        Vale também no meio de uma vaza: a mão pode acabar antes, quando uma dupla corre."""
        raise NotImplementedError("aula 26: escreva aqui")


def visao_da_mao(jogador: int, vez: int | None, maos: list[list[Carta]], na_mesa: list[tuple[int, Carta]],
                 monte: list[Carta] = (), vira: list[Carta] = ()) -> Visao:
    """Aula 26. O que o jogador vê: a mão dele, quantas cartas os outros três têm (o parceiro
    também é outro), as cartas da mesa, a vira e o monte fechado (um None por carta).

    na_mesa traz pares (quem jogou, carta), na ordem; quem jogou vai em extras["jogou"].
    Tudo em cópia: nada do que a visão entrega muda a mão de verdade."""
    raise NotImplementedError("aula 26: escreva aqui")


# ---------- aula 27 ----------
def valor_da_manilha(vira: Carta) -> str:
    """Aula 27. No paulista, a manilha é o valor seguinte ao da vira (depois do 3 vem o 4)."""
    raise NotImplementedError("aula 27: escreva aqui")


def forca(carta: Carta, regras: RegrasTruco = REGRAS["padrao"], vira: Carta | None = None) -> int:
    """Aula 27. Força da carta: 0 (o 4) a 9 (o 3) nas comuns, 10 a 13 nas manilhas.

    ValueError se a carta não é do baralho de 40 (8, 9, 10 e coringa ficam fora)."""
    raise NotImplementedError("aula 27: escreva aqui")


def comparar(a: Carta, b: Carta, regras: RegrasTruco = REGRAS["padrao"], vira: Carta | None = None) -> int:
    """Aula 27. 1 se a vence, -1 se b vence, 0 se empatam (cangou)."""
    raise NotImplementedError("aula 27: escreva aqui")


def eh_manilha(carta: Carta, regras: RegrasTruco = REGRAS["padrao"], vira: Carta | None = None) -> bool:
    """Aula 27. Se a carta é uma das quatro manilhas, pela regra e pela vira."""
    raise NotImplementedError("aula 27: escreva aqui")


def quem_leva(vaza: list[tuple[int, Carta]], regras: RegrasTruco = REGRAS["padrao"],
              vira: Carta | None = None) -> int | None:
    """Aula 27. O jogador que leva a vaza, ou None se ela cangou (empate entre as duplas).

    vaza traz pares (quem jogou, carta), na ordem da mesa. Se as cartas mais fortes são da
    mesma dupla, não é empate: leva quem jogou a primeira delas. ValueError na vaza vazia."""
    raise NotImplementedError("aula 27: escreva aqui")


def vencedor_da_mao(resultados: list[int | None]) -> int | None | str:
    """Aula 27. Dupla que ganhou a mão pelas vazas (None = empate em cada vaza), None se ninguém
    ganhou (as três empataram) ou "segue" se a mão continua.

    Duas vazas ganham. Empatou a primeira, decide a próxima que tiver vencedor.
    Empatou depois de alguém ganhar uma, ganha quem fez a primeira."""
    raise NotImplementedError("aula 27: escreva aqui")


# ---------- aula 28 ----------
class TrucoInvalido(ValueError):
    """Um pedido ou uma resposta que a máquina do truco não aceita no estado em que está."""


# De cada estado, o que se pode dizer e em que estado a conversa fica.
# O par que não está na tabela não existe: ninguém responde ao que não foi pedido.
TRANSICOES = {
    ("calada", "pedir"): "pedida",
    ("pedida", "pedir"): "pedida",          # aumentar: seis, nove, doze
    ("pedida", "aceitar"): "aceita",
    ("pedida", "correr"): "encerrada",
    ("aceita", "pedir"): "pedida",
}                                           # de "encerrada" e de "trancada" não sai nada


class MaquinaDoTruco:
    """Aula 28. Em que pé está a conversa da mão: 1 → 3 → 6 → 9 → 12.

    estado      "calada", "pedida", "aceita", "encerrada" ou "trancada" (mão de 11 e mão de ferro)
    valor       o que a mão vale agora
    pedido      o valor pedido e ainda não respondido, ou None
    quem_pediu  a dupla que pediu por último, ou None: até a outra falar, ela não diz mais nada

    Quem diz o que pode é a tabela TRANSICOES. Uma ação recusada não muda nada na máquina."""

    def __init__(self, regras: RegrasTruco = REGRAS["padrao"], mao_de_onze: bool = False,
                 valor: int | None = None) -> None:
        raise NotImplementedError("aula 28: escreva aqui")

    def seguinte(self) -> int | None:
        """O próximo valor da escada, contado do pedido (se há um) ou do valor da mão; None no fim."""
        raise NotImplementedError("aula 28: escreva aqui")

    def pode(self, acao: str, dupla_: int) -> bool:
        """Se a dupla pode "pedir", "aceitar" ou "correr" agora."""
        raise NotImplementedError("aula 28: escreva aqui")

    def pedir(self, dupla_: int) -> int:
        """A dupla pede truco ou aumenta (seis, nove, doze). Devolve o valor pedido.

        Aumentar aceita o pedido anterior: se a outra correr, é ele que vale."""
        raise NotImplementedError("aula 28: escreva aqui")

    def aceitar(self, dupla_: int) -> None:
        """A mão passa a valer o que foi pedido."""
        raise NotImplementedError("aula 28: escreva aqui")

    def correr(self, dupla_: int) -> int:
        """A mão acaba. Devolve quanto a outra dupla ganha: o valor de antes do pedido."""
        raise NotImplementedError("aula 28: escreva aqui")


class JogadorDoTruco:
    """Aula 28. A IA do autor, uma árvore de decisão pequena:

    pediram? com o zap, aumenta (se der) ou aceita; com outra manilha, aceita;
             com pelo menos `boas` cartas entre A, 2 e 3, aceita; senão, corre.
    é a vez? com o zap, pede; senão, joga a carta mais forte.

    Na última vaza, quem já jogou também responde, e a mão está vazia: não tem zap, nem manilha,
    nem carta boa."""

    def __init__(self, regras: RegrasTruco = REGRAS["padrao"], boas: int = 2) -> None:
        raise NotImplementedError("aula 28: escreva aqui")

    def escolher(self, visao: Visao, jogadas: list[Jogada]) -> Jogada:
        """Recebe só a visão: a IA também não sabe as cartas do parceiro."""
        raise NotImplementedError("aula 28: escreva aqui")


class Truco(MotorBase):
    """Aula 28. Jogadas: "jogar X", "trucar" (pede ou aumenta), "aceitar" e "correr".
    Na mão de 11, a dupla que tem 11 escolhe "aceitar" (jogar a mão) ou "correr".
    O placar é por dupla: {0: jogadores 0 e 2, 1: jogadores 1 e 3}.

    Simplificações: na mão de 11 a dupla decide sem ver as cartas do parceiro, e na mão de
    ferro (as duas com 11) as cartas não são jogadas às cegas: só não há truco."""

    def __init__(self, regras: RegrasTruco = REGRAS["padrao"], semente: int = 0) -> None:
        raise NotImplementedError("aula 28: escreva aqui")

    def jogadores(self):
        raise NotImplementedError("aula 28: escreva aqui")

    def vez(self):
        raise NotImplementedError("aula 28: escreva aqui")

    def visao(self, jogador):
        raise NotImplementedError("aula 28: escreva aqui")

    def jogadas_legais(self):
        raise NotImplementedError("aula 28: escreva aqui")

    def aplicar(self, jogada):
        raise NotImplementedError("aula 28: escreva aqui")

    def situacao(self):
        raise NotImplementedError("aula 28: escreva aqui")

    def cartas_em_jogo(self):
        raise NotImplementedError("aula 28: escreva aqui")

    def escondidas(self, jogador):
        raise NotImplementedError("aula 28: escreva aqui")

    def baralho_completo(self):
        raise NotImplementedError("aula 28: escreva aqui")
