"""Aula 30. As k melhores mãos, sem guardar todas."""
import random
import tracemalloc

import pytest
from apoio import cs

from baralho.cartas import novo_baralho
from baralho.poquer import classificar, os_melhores

CHEGADAS = [("Ana", cs("3♥ 3♠ 8♦ J♣ K♥")), ("Bruno", cs("Q♣ Q♦ Q♥ Q♠ 3♣")), ("Carla", cs("2♥ 6♥ 9♥ J♥ K♥")),
            ("professor", cs("2♣ 6♣ 9♦ J♠ K♦")), ("visita", cs("7♥ 7♠ 7♦ 2♦ 2♠"))]


def test_o_podio():
    assert os_melhores(CHEGADAS, 3) == ["Bruno", "visita", "Carla"]


def test_so_a_melhor():
    assert os_melhores(CHEGADAS, 1) == ["Bruno"]


@pytest.mark.parametrize("k", [5, 6, 100])
def test_menos_maos_que_lugares(k):
    assert os_melhores(CHEGADAS, k) == ["Bruno", "visita", "Carla", "Ana", "professor"]


def test_nenhum_lugar_e_nenhuma_mao():
    assert os_melhores(CHEGADAS, 0) == [] and os_melhores([], 3) == []


def test_k_negativo():
    with pytest.raises(ValueError):
        os_melhores(CHEGADAS, -1)


@pytest.mark.parametrize("k, certo", [(1, ["Bruno"]), (2, ["Bruno", "Ana"]), (3, ["Bruno", "Ana", "Carla"])])
def test_no_empate_a_que_chegou_antes(k, certo):
    iguais = [("Bruno", cs("10♦ J♠ Q♥ K♣ A♣")), ("Ana", cs("10♣ J♥ Q♠ K♦ A♠")), ("Carla", cs("10♥ J♦ Q♣ K♠ A♥"))]
    assert os_melhores(iguais, k) == certo


def test_a_mesma_pessoa_pode_subir_duas_vezes():
    duas = [("Ana", cs("9♥ 9♦ 9♠ 9♣ 2♥")), ("Bruno", cs("2♣ 4♥ 7♦ 9♠ J♦")), ("Ana", cs("8♥ 8♦ 8♠ 8♣ 2♥"))]
    assert os_melhores(duas, 2) == ["Ana", "Ana"]


def test_aceita_um_gerador():
    assert os_melhores((par for par in CHEGADAS), 2) == ["Bruno", "visita"]


@pytest.mark.parametrize("k", [1, 3, 10, 200])
def test_igual_a_ordenar_tudo(k):
    rng, baralho = random.Random(k), novo_baralho()
    noite = [(f"mão {i}", rng.sample(baralho, 5)) for i in range(2_000)]
    em_ordem = sorted(noite, key=lambda par: classificar(par[1]), reverse=True)
    assert os_melhores(noite, k) == [nome for nome, _ in em_ordem[:k]]


def test_nao_guarda_a_noite_inteira():
    rng, baralho = random.Random(1), novo_baralho()
    noite = ((f"mão {i}", rng.sample(baralho, 5)) for i in range(20_000))
    tracemalloc.start()
    os_melhores(noite, 3)
    pico = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    assert pico < 200_000, "guarde só o pódio, e não todas as mãos"


def test_a_lista_recebida_nao_muda():
    copia = list(CHEGADAS)
    os_melhores(copia, 2)
    assert copia == CHEGADAS
