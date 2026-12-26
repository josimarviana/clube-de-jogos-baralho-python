"""Aula 30. Quem está na frente, com gente entrando e correndo."""
import random
import time

import pytest
from apoio import cs

from baralho.cartas import novo_baralho
from baralho.heap import HeapVazio
from baralho.poquer import RankingDaMesa, classificar

MESA = {"Ana": "Q♦ J♥ 7♠ 5♦ 5♥",
        "Bruno": "9♦ 9♥ 6♠ 4♦ 4♥",
        "Carla": "J♦ J♣ J♠ 4♣ 4♠",
        "professor": "K♥ K♣ 10♦ 10♠ 8♦",
        "cadeira 5": "10♣ 9♠ 3♥ 2♣ 2♠",
        "cadeira 6": "A♣ 8♥ 8♣ 8♠ 6♣",
        "cadeira 7": "K♦ 7♣ 6♥ 5♠ 3♣",
        "cadeira 8": "A♦ A♠ Q♣ 7♥ 2♦",
        "cadeira 9": "Q♠ 10♥ 3♦ 3♠ 2♥"}


def mesa_cheia():
    r = RankingDaMesa()
    for nome, mao in MESA.items():
        r.entrar(nome, cs(mao))
    return r


def test_quem_esta_na_frente_a_cada_chegada():
    r, frente = RankingDaMesa(), []
    for nome, mao in MESA.items():
        r.entrar(nome, cs(mao))
        frente.append(r.lider())
    assert frente == ["Ana", "Bruno"] + ["Carla"] * 7


def test_quando_a_carla_corre():
    r = mesa_cheia()
    r.correr("Carla")
    assert r.lider() == "cadeira 6" and len(r) == 8


def test_perguntar_nao_tira_ninguem():
    r = mesa_cheia()
    assert [r.lider() for _ in range(3)] == ["Carla"] * 3 and len(r) == 9


def test_corre_quem_nao_esta_na_frente():
    r = mesa_cheia()
    r.correr("cadeira 6")
    assert r.lider() == "Carla" and len(r) == 8
    r.correr("Carla")
    assert r.lider() == "professor"


def test_correm_todos_da_frente_para_tras():
    r, ordem = mesa_cheia(), []
    for _ in MESA:
        ordem.append(r.lider())
        r.correr(ordem[-1])
    assert len(r) == 0
    assert ordem == sorted(MESA, key=lambda n: classificar(cs(MESA[n])), reverse=True)


def test_no_empate_quem_entrou_antes():
    r = RankingDaMesa()
    r.entrar("Bruno", cs("10♦ J♠ Q♥ K♣ A♣"))
    r.entrar("Ana", cs("10♣ J♥ Q♠ K♦ A♠"))
    assert r.lider() == "Bruno"


def test_quem_correu_e_voltou_vale_a_mao_nova():
    r = mesa_cheia()
    r.correr("Carla")
    r.entrar("Carla", cs("2♣ 4♥ 7♦ 9♠ J♦"))
    assert r.lider() == "cadeira 6" and len(r) == 9


def test_trocar_de_cartas_sem_correr():
    r = mesa_cheia()
    r.entrar("Carla", cs("2♣ 4♥ 7♦ 9♠ J♦"))        # piorou
    assert r.lider() == "cadeira 6" and len(r) == 9
    r.entrar("Ana", cs("9♥ 9♦ 9♠ 9♣ 2♥"))          # melhorou
    assert r.lider() == "Ana" and len(r) == 9


def test_a_mao_antiga_nao_volta():
    r = mesa_cheia()
    r.entrar("Carla", cs("2♣ 4♥ 7♦ 9♠ J♦"))
    r.correr("Carla")
    assert r.lider() == "cadeira 6"
    r.correr("cadeira 6")
    assert r.lider() == "professor"


def test_mesa_vazia():
    r = RankingDaMesa()
    assert len(r) == 0
    with pytest.raises(HeapVazio):
        r.lider()


def test_ultimo_a_correr_deixa_a_mesa_vazia():
    r = RankingDaMesa()
    r.entrar("Ana", cs("9♥ 9♦ 9♠ 9♣ 2♥"))
    r.correr("Ana")
    assert len(r) == 0
    with pytest.raises(HeapVazio):
        r.lider()
    r.entrar("Bruno", cs("2♣ 4♥ 7♦ 9♠ J♦"))
    assert r.lider() == "Bruno"


def test_correr_quem_nao_esta():
    r = mesa_cheia()
    with pytest.raises(KeyError):
        r.correr("cadeira 10")
    r.correr("Ana")
    with pytest.raises(KeyError):
        r.correr("Ana")
    assert len(r) == 8


def test_mao_invalida_nao_muda_a_mesa():
    r = mesa_cheia()
    for mao in ["9♥ 9♦ 9♠ 9♣", "9♥ 9♥ 9♠ 9♣ 2♥"]:
        with pytest.raises(ValueError):
            r.entrar("Carla", cs(mao))
        with pytest.raises(ValueError):
            r.entrar("visita", cs(mao))
    assert r.lider() == "Carla" and len(r) == 9


@pytest.mark.parametrize("semente", range(4))
def test_uma_noite_de_entradas_e_saidas(semente):
    rng, baralho = random.Random(semente), novo_baralho()
    r, certo = RankingDaMesa(), {}
    for vez in range(500):
        nome = f"cadeira {rng.randrange(12)}"
        if nome in certo and rng.random() < 0.6:
            r.correr(nome)
            del certo[nome]
        else:
            mao = rng.sample(baralho, 5)
            r.entrar(nome, mao)
            certo[nome] = (classificar(mao), -vez)
        assert len(r) == len(certo)
        if certo:
            assert r.lider() == max(certo, key=certo.get)


def test_a_mesa_da_escola_inteira():
    rng, baralho = random.Random(30), novo_baralho()
    maos = [rng.sample(baralho, 5) for _ in range(20_000)]
    limite = time.perf_counter() + 5
    r = RankingDaMesa()
    for i, mao in enumerate(maos):
        r.entrar(f"pessoa {i}", mao)
        r.lider()
        assert time.perf_counter() < limite, "demorou: alguma operação percorre a mesa inteira?"
    notas = []
    for _ in maos:
        lider = r.lider()
        notas.append(classificar(maos[int(lider.split()[1])]))
        r.correr(lider)
        assert time.perf_counter() < limite, "demorou: alguma operação percorre a mesa inteira?"
    assert notas == sorted(notas, reverse=True) and len(r) == 0
