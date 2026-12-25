"""Aula 21. O caderno de respostas: os mesmos grupos da aula 20, sem recalcular."""
import random
import signal

import pytest
from apoio import cs

from baralho.cartas import novo_baralho
from baralho.escopa import soma_na_escopa, subconjuntos_que_somam, subconjuntos_que_somam_memo


@pytest.fixture(autouse=True)
def no_maximo_dois_segundos():
    """Falha em vez de travar. No Windows, que não tem o SIGALRM, roda sem a proteção."""
    if not hasattr(signal, "SIGALRM"):
        yield
        return

    def estourou(*_):
        raise AssertionError("mais de 2 s: a recursão consulta o caderno antes de calcular?")

    antigo = signal.signal(signal.SIGALRM, estourou)
    signal.alarm(2)
    try:
        yield
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, antigo)


def grupos(achados):
    """Os grupos sem olhar a ordem, conferindo que nenhum veio duas vezes."""
    vistos = {frozenset(g) for g in achados}
    assert len(vistos) == len(achados), "há grupo repetido"
    return vistos


def mesa_ao_acaso(semente, quantas):
    return random.Random(semente).sample(novo_baralho(40), quantas)


# ---- normais ----

@pytest.mark.parametrize("semente", range(5))
@pytest.mark.parametrize("alvo", [5, 10, 14])
def test_os_mesmos_grupos_da_aula_20(semente, alvo):
    mesa = mesa_ao_acaso(semente, 12)
    assert grupos(subconjuntos_que_somam_memo(mesa, alvo)) == grupos(subconjuntos_que_somam(mesa, alvo))


def test_uma_mesa_depois_da_outra():
    """O caderno de uma mesa não serve para a seguinte, mesmo com a mesma falta."""
    assert grupos(subconjuntos_que_somam_memo(cs("K♠ 3♣ 7♦"), 10)) == {frozenset(cs("K♠")), frozenset(cs("3♣ 7♦"))}
    assert grupos(subconjuntos_que_somam_memo(cs("4♥ 6♣ 2♦"), 10)) == {frozenset(cs("4♥ 6♣"))}
    assert subconjuntos_que_somam_memo(cs("2♠ A♥ Q♣"), 5) == []


def test_as_quarenta_cartas():
    achados = subconjuntos_que_somam_memo(novo_baralho(40), 10)
    assert len(grupos(achados)) == 1702 and all(soma_na_escopa(list(g)) == 10 for g in achados)


# ---- limites ----

@pytest.mark.parametrize("cartas, alvo", [("", 15), ("K♠", 0), ("K♠ 2♣", -3), ("2♣ 3♦", 14)])
def test_nenhum_grupo(cartas, alvo):
    assert subconjuntos_que_somam_memo(cs(cartas), alvo) == []


def test_so_cartas_pares_nunca_dao_impar():
    """Trinta e duas cartas pares, de dois baralhos, e alvo 81. Sem o caderno, a busca não acaba."""
    pares = [carta for carta in novo_baralho(40) * 2 if soma_na_escopa([carta]) in (2, 4, 6, 8)]
    assert len(pares) == 32
    assert subconjuntos_que_somam_memo(pares, 81) == []


def test_estragar_a_resposta_nao_estraga_a_proxima():
    mesa = cs("K♠ 3♣ 7♦")
    subconjuntos_que_somam_memo(mesa, 10).clear()
    assert len(subconjuntos_que_somam_memo(mesa, 10)) == 2
    assert mesa == cs("K♠ 3♣ 7♦"), "a mesa recebida não muda"


# ---- inválidos ----

@pytest.mark.parametrize("mesa", ["8♣ 3♣ 2♠", "K♠ 3♣ 9♥"])
def test_carta_fora_do_baralho_de_40(mesa):
    with pytest.raises(ValueError):
        subconjuntos_que_somam_memo(cs(mesa), 10)
