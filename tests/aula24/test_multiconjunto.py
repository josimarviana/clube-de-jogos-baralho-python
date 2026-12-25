"""Aula 24. O multiconjunto: as cópias de cada carta nos dois baralhos do Buraco, e o coringa."""
import random
import signal
from collections import Counter

import pytest
from apoio import c, cs

from baralho.cartas import novo_baralho
from baralho.multiconjunto import Multiconjunto

MESA = "3♥ 4♥ 5♥ 5♣ 5♠ 5♦ 5♥"          # a mesa da Carla: dois 5♥


@pytest.fixture
def ate_2_segundos():
    """Interrompe o teste que passa de 2 s (no Windows, sem SIGALRM, ele só demora)."""
    if not hasattr(signal, "SIGALRM"):
        yield
        return

    def estourou(*_):
        raise AssertionError("mais de 2 s: contar olha as cartas uma por uma?")

    antigo = signal.signal(signal.SIGALRM, estourou)
    signal.alarm(2)
    try:
        yield
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, antigo)


def contagem(m):
    """O que se vê percorrendo o multiconjunto."""
    return Counter(m)


# ---------- contar ----------

def test_a_mesa_da_carla():
    m = Multiconjunto(cs(MESA))
    assert len(m) == 7
    assert m.contar(c("5♥")) == 2 and m.contar(c("4♥")) == 1


def test_a_carta_que_nao_esta_vale_zero():
    m = Multiconjunto(cs(MESA))
    assert m.contar(c("K♦")) == 0 and c("K♦") not in m
    assert len(m) == 7 and contagem(m) == Counter(cs(MESA))


def test_percorrer_entrega_cada_copia():
    m = Multiconjunto(cs("7♥ 2♣ 7♥ * *"))
    assert contagem(m) == Counter(cs("* * 2♣ 7♥ 7♥"))


def test_a_ordem_de_chegada_nao_importa():
    cartas = cs(MESA)
    for semente in range(20):
        random.Random(semente).shuffle(cartas)
        assert contagem(Multiconjunto(cartas)) == Counter(cs(MESA))


def test_adicionar_soma_uma_copia():
    m = Multiconjunto(cs("5♥"))
    m.adicionar(c("5♥"))
    m.adicionar(c("5♣"))
    assert m.contar(c("5♥")) == 2 and m.contar(c("5♣")) == 1 and len(m) == 3


def test_remover_tira_uma_copia_so():
    m = Multiconjunto(cs(MESA))
    m.remover(c("5♥"))
    assert m.contar(c("5♥")) == 1 and c("5♥") in m and len(m) == 6


def test_remover_a_ultima_copia():
    m = Multiconjunto(cs("5♥ 5♥ 4♥"))
    m.remover(c("5♥"))
    m.remover(c("5♥"))
    assert c("5♥") not in m and m.contar(c("5♥")) == 0
    assert list(m) == cs("4♥") and len(m) == 1


def test_sair_e_voltar():
    m = Multiconjunto(cs("5♥ 5♥"))
    m.remover(c("5♥"))
    m.adicionar(c("5♥"))
    assert m.contar(c("5♥")) == 2


# ---------- o limite ----------

def test_os_dois_baralhos_inteiros_cabem():
    m = Multiconjunto(novo_baralho(52, 2, 4))
    assert len(m) == 108 and m.contar(c("*")) == 4
    assert all(m.contar(carta) == 2 for carta in novo_baralho())


@pytest.mark.parametrize("carta", ["5♥", "K♠", "*"])
def test_nada_entra_no_baralho_completo(carta):
    m = Multiconjunto(novo_baralho(52, 2, 4))
    with pytest.raises(ValueError):
        m.adicionar(c(carta))
    assert len(m) == 108


def test_a_recusa_nao_muda_nada():
    m = Multiconjunto(cs(MESA))
    with pytest.raises(ValueError):
        m.adicionar(c("5♥"))
    assert contagem(m) == Counter(cs(MESA)) and len(m) == 7


def test_o_limite_de_cada_carta():
    m = Multiconjunto()
    assert m.limite(c("5♥")) == 2 and m.limite(c("*")) == 4
    m = Multiconjunto(baralhos=6, coringas=0)
    assert m.limite(c("5♥")) == 6 and m.limite(c("*")) == 0


def test_um_baralho_sem_coringas():
    m = Multiconjunto(cs("5♥"), baralhos=1, coringas=0)
    for carta in ("5♥", "*"):
        with pytest.raises(ValueError):
            m.adicionar(c(carta))
    assert list(m) == cs("5♥")


def test_o_limite_vale_para_as_cartas_do_comeco():
    with pytest.raises(ValueError):
        Multiconjunto(cs("5♥ 5♥ 5♥"))


def test_vazio():
    m = Multiconjunto()
    assert len(m) == 0 and list(m) == [] and c("5♥") not in m


def test_cada_multiconjunto_tem_as_suas_cartas():
    a, b = Multiconjunto(), Multiconjunto()
    a.adicionar(c("5♥"))
    assert len(b) == 0


@pytest.mark.parametrize("carta", ["K♦", "*"])
def test_remover_o_que_nao_esta(carta):
    m = Multiconjunto(cs(MESA))
    with pytest.raises(ValueError):
        m.remover(c(carta))
    assert contagem(m) == Counter(cs(MESA)) and len(m) == 7


def test_remover_uma_vez_a_mais():
    m = Multiconjunto(cs("5♥"))
    m.remover(c("5♥"))
    with pytest.raises(ValueError):
        m.remover(c("5♥"))
    m.adicionar(c("5♥"))
    assert m.contar(c("5♥")) == 1 and len(m) == 1


def test_perguntar_nao_depende_do_tamanho(ate_2_segundos):
    m = Multiconjunto(novo_baralho(52, 200, 0), baralhos=200)
    for _ in range(100):
        for carta in novo_baralho():
            assert m.contar(carta) == 200


# ---------- o que falta, e o coringa ----------

def test_o_que_falta_sair():
    baralho = novo_baralho(52, 2, 4)
    vistas = Multiconjunto(cs(MESA))
    faltam = Counter(vistas.faltam(baralho))
    assert sum(faltam.values()) == 101
    assert faltam[c("5♥")] == 0 and faltam[c("4♥")] == 1 and faltam[c("8♥")] == 2


def test_faltam_conta_as_copias():
    mao = Multiconjunto(cs("7♠ 7♠ 8♠ 10♠"))
    assert mao.faltam(cs("7♠ 8♠ 9♠ 10♠")) == cs("9♠")
    assert mao.faltam(cs("7♠ 7♠")) == []
    assert Multiconjunto(cs("7♠")).faltam(cs("7♠ 7♠")) == cs("7♠")


def test_faltam_nao_muda_a_mao():
    mao = Multiconjunto(cs("7♠ 8♠ *"))
    mao.faltam(cs("7♠ 8♠ 9♠"))
    mao.fecha(cs("7♠ 8♠ 9♠"))
    assert contagem(mao) == Counter(cs("7♠ 8♠ *"))


def test_fecha_sem_coringa():
    mao = Multiconjunto(cs("7♠ 8♠ 9♠ K♦"))
    assert mao.fecha(cs("7♠ 8♠ 9♠"))
    assert not mao.fecha(cs("8♠ 9♠ 10♠"))


def test_o_coringa_paga_uma_falta():
    mao = Multiconjunto(cs("7♠ 9♠ K♦ *"))
    assert mao.fecha(cs("7♠ 8♠ 9♠")) and mao.fecha(cs("8♠ 9♠ 10♠")) is False


def test_no_maximo_um_coringa_por_jogo():
    mao = Multiconjunto(cs("7♠ * *"))
    assert not mao.fecha(cs("7♠ 8♠ 9♠"))
    assert mao.fecha(cs("7♠ 8♠ 9♠"), maximo=2)
    assert not mao.fecha(cs("7♠ 8♠ 9♠ 10♠"), maximo=3)


def test_coringa_proibido():
    mao = Multiconjunto(cs("7♠ 9♠ *"))
    assert not mao.fecha(cs("7♠ 8♠ 9♠"), maximo=0)


def test_o_coringa_entra_no_lugar_de_carta_esgotada():
    mesa = Multiconjunto(cs(MESA))                       # os dois 5♥ já saíram
    mesa.adicionar(c("*"))
    mao = Multiconjunto(cs("6♥ 7♥ *"))
    assert mao.fecha(cs("5♥ 6♥ 7♥"))
    assert mesa.contar(c("5♥")) == 2 and mesa.contar(c("*")) == 1


def test_alvo_com_coringa():
    with pytest.raises(ValueError):
        Multiconjunto(cs("7♠ 8♠ *")).fecha(cs("7♠ 8♠ *"))


# ---------- nenhuma carta some ----------

@pytest.mark.parametrize("semente", range(5))
def test_as_108_cartas_continuam_na_mesa(semente):
    rng = random.Random(semente)
    total = Counter(novo_baralho(52, 2, 4))
    montes = [Multiconjunto(novo_baralho(52, 2, 4))] + [Multiconjunto() for _ in range(6)]
    for _ in range(400):
        de, para = rng.sample(montes, 2)
        if len(de):
            carta = rng.choice(sorted(de, key=str))
            de.remover(carta)
            para.adicionar(carta)
    assert sum((contagem(m) for m in montes), Counter()) == total
    assert sum(len(m) for m in montes) == 108
