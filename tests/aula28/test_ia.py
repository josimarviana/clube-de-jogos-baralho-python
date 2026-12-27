"""Aula 28. A árvore de decisão da IA."""
from itertools import combinations

import pytest
from apoio import cs
from contrato import Jogada, Visao

from baralho.cartas import novo_baralho
from baralho.truco import REGRAS, JogadorDoTruco, Truco

RESPOSTAS = [Jogada(0, "aceitar"), Jogada(0, "correr"), Jogada(0, "trucar")]


def visao(cartas, vira=()):
    return Visao(0, 0, tuple(cartas), {1: 3, 2: 3, 3: 3}, {"mesa": (), "monte": (), "vira": tuple(vira)}, {0: 0, 1: 0})


def responde(texto, regras="padrao", vira="", opcoes=RESPOSTAS, **k):
    return JogadorDoTruco(REGRAS[regras], **k).escolher(visao(cs(texto), cs(vira)), opcoes).tipo


def na_vez(texto, regras="padrao", vira="", pode_pedir=True):
    mao = cs(texto)
    jogadas = [Jogada(0, "jogar", (c,)) for c in mao] + ([Jogada(0, "trucar")] if pode_pedir else [])
    return str(JogadorDoTruco(REGRAS[regras]).escolher(visao(mao, cs(vira)), jogadas))


@pytest.mark.parametrize("mao, resposta", [
    ("4♣ 5♥ 6♦", "trucar"),        # o zap: seis!
    ("7♥ 5♥ 6♦", "aceitar"),       # outra manilha
    ("7♦ 5♥ 6♦", "aceitar"),       # a menor das manilhas
    ("3♥ 2♠ 4♦", "aceitar"),       # duas boas
    ("A♥ A♦ 4♦", "aceitar"),       # o ás comum também é carta boa
    ("3♥ K♠ K♦", "correr"),        # uma boa só: o rei não conta
    ("4♥ 5♠ 6♦", "correr"),        # a mão da história
    ("3♥", "correr"),              # no fim da mão, com uma carta
    ("", "correr"),                # e com nenhuma: quem já jogou também responde
])
def test_a_resposta(mao, resposta):
    assert responde(mao) == resposta


def test_com_o_zap_e_sem_poder_aumentar_aceita():
    assert responde("4♣ 5♥ 6♦", opcoes=RESPOSTAS[:2]) == "aceitar"


def test_no_paulista_quem_manda_e_a_vira():
    assert responde("7♣ 4♥ 5♥", "paulista", "6♥") == "trucar"      # o 7 de paus é o zap desta mão
    assert responde("4♣ 5♥ 6♦", "paulista", "6♥") == "correr"      # e o 4 de paus, um quatro
    assert responde("7♠ 4♥ 5♥", "paulista", "6♥") == "aceitar"


@pytest.mark.parametrize("boas, aceita", [(0, 9880), (1, 7580), (2, 4280), (3, 2905), (4, 2740)])
def test_as_9880_maos(boas, aceita):
    """Quantas mãos de três cartas não correm, para cada limite de cartas boas."""
    ia = JogadorDoTruco(boas=boas)
    respostas = [ia.escolher(visao(mao), RESPOSTAS).tipo for mao in combinations(novo_baralho(40), 3)]
    assert len(respostas) == 9880
    assert len(respostas) - respostas.count("correr") == aceita
    assert respostas.count("trucar") == 741                          # as que têm o zap


def test_na_vez():
    assert na_vez("4♣ 5♥ 6♦") == "trucar"
    assert na_vez("4♣ 5♥ 6♦", pode_pedir=False) == "jogar 4♣"
    assert na_vez("7♥ 5♥ 6♦") == "jogar 7♥"
    assert na_vez("4♥ 3♠ 6♦") == "jogar 3♠"
    assert na_vez("A♣ 3♠ 6♦", "paulista", "K♥") == "trucar"


@pytest.mark.parametrize("nome", list(REGRAS))
def test_quatro_ias_terminam(nome):
    r = REGRAS[nome]
    ia = JogadorDoTruco(r)
    for semente in range(20):
        t = Truco(r, semente)
        for _ in range(2000):
            if t.situacao().terminou:
                break
            t.jogar(ia.escolher(t.visao(t.vez()), t.jogadas_legais()))
        assert t.situacao().terminou


class SempreTruca(JogadorDoTruco):
    """O visitante: pede truco em toda mão, com qualquer carta."""

    def escolher(self, visao, jogadas):
        for j in jogadas:
            if j.tipo == "trucar" and visao.extras["valor"] == 1 and not visao.extras["pedido"]:
                return j
        return super().escolher(visao, jogadas)


def vitorias_do_visitante(boas, partidas=300):
    visitante, ia, ganhas = SempreTruca(), JogadorDoTruco(boas=boas), 0
    for semente in range(partidas):
        t = Truco(semente=semente)
        while not t.situacao().terminou:
            quem = visitante if t.vez() % 2 == 0 else ia
            t.jogar(quem.escolher(t.visao(t.vez()), t.jogadas_legais()))
        ganhas += 0 in t.situacao().vencedores
    return ganhas


def test_blefar_sempre_deixa_de_compensar():
    assert vitorias_do_visitante(boas=4) > 150 > vitorias_do_visitante(boas=2)
