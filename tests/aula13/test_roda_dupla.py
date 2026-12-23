"""Aula 13. A lista circular dupla: cada nó conhece o próximo e o anterior, e a vez gira
nos dois sentidos.

Os testes olham para dentro da roda pelo _atual (o nó de quem tem a vez) e conferem as
duas setas de cada nó: quem aponta para a frente tem de ser apontado de volta.
"""
import signal

import pytest

from baralho.roda import RodaDupla, RodaVazia


@pytest.fixture(autouse=True)
def no_maximo_dois_segundos():
    """Falha em vez de travar: numa roda circular, um laço sem saída nunca termina.

    Vale para todos os testes deste arquivo. No Windows, que não tem o SIGALRM, roda sem a proteção."""
    if not hasattr(signal, "SIGALRM"):
        yield
        return

    def estourou(*_):
        raise AssertionError("mais de 2 s: um laço que não sai da roda?")

    antigo = signal.signal(signal.SIGALRM, estourou)
    signal.alarm(2)
    try:
        yield
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, antigo)


def roda(texto=""):
    """roda("Ana Bruno Carla"): a vez começa com o primeiro, girando no sentido horário."""
    return RodaDupla(texto.split())


def setas(r):
    """Os valores pelas setas proximo e pelas setas anterior, a partir de quem tem a vez,
    sem usar o __iter__. Confere que cada seta tem a sua volta e que o círculo fecha."""
    if r._atual is None:
        return [], []
    frente, tras = [], []
    no = r._atual
    for _ in range(len(r)):
        assert no.proximo.anterior is no, f"a seta de {no.valor} para a frente não tem volta"
        assert no.anterior.proximo is no, f"a seta de {no.valor} para trás não tem volta"
        frente.append(no.valor)
        no = no.proximo
    assert no is r._atual, "depois de uma volta pelo proximo, as setas voltam a quem tem a vez"
    no = r._atual
    for _ in range(len(r)):
        tras.append(no.valor)
        no = no.anterior
    assert no is r._atual, "depois de uma volta pelo anterior, também"
    return frente, tras


# ---------- normais ----------

def test_a_vez_gira_nos_dois_sentidos():
    r = roda("Ana Bruno Carla professor")
    assert r.atual == "Ana" and r.horario
    assert r.avancar() == "Bruno"
    r.inverter()
    assert not r.horario
    assert [r.avancar() for _ in range(3)] == ["Ana", "professor", "Carla"]
    assert list(r) == ["Carla", "Bruno", "Ana", "professor"], "a volta segue o sentido atual"


def test_cada_seta_tem_a_sua_volta():
    r = roda("Ana Bruno Carla professor")
    frente, tras = setas(r)
    assert frente == ["Ana", "Bruno", "Carla", "professor"]
    assert tras == ["Ana", "professor", "Carla", "Bruno"]
    assert r._atual.anterior.valor == "professor", "o anterior da vez é quem joga por último"


def test_inverter_nao_mexe_nas_setas():
    r = roda("Ana Bruno Carla")
    antes = [(id(n), id(n.proximo), id(n.anterior)) for n in (r._atual, r._atual.proximo,
                                                             r._atual.anterior)]
    r.inverter()
    depois = [(id(n), id(n.proximo), id(n.anterior)) for n in (r._atual, r._atual.proximo,
                                                              r._atual.anterior)]
    assert antes == depois, "inverter só troca o sentido: nenhuma seta muda"
    assert r.atual == "Ana", "e não passa a vez"
    r.inverter()
    assert list(r) == ["Ana", "Bruno", "Carla"], "duas inversões voltam ao sentido de antes"


def test_inserir_entra_no_fim_da_volta_no_sentido_atual():
    r = roda("Ana Bruno")
    r.inserir("Carla")
    assert list(r) == ["Ana", "Bruno", "Carla"], "no sentido horário, entra antes da vez"
    r.inverter()                                  # a volta agora é Ana, Carla, Bruno
    r.inserir("professor")
    assert r.atual == "Ana", "quem chega não pega a vez"
    assert list(r) == ["Ana", "Carla", "Bruno", "professor"], "entra no fim da volta nova"
    frente, _ = setas(r)
    assert frente == ["Ana", "professor", "Bruno", "Carla"], "entre a Ana e o Bruno, pelas setas"


def test_a_dama_do_bruno():
    r = roda("Ana Bruno Carla professor")
    r.avancar()                                   # a vez é do Bruno, que joga a dama
    r.inverter()
    assert r.avancar() == "Ana", "depois do Bruno, no outro sentido, vem a Ana"
    assert r.avancar() == "professor"


def test_sair_na_sua_vez_passa_ao_seguinte_no_sentido_atual():
    r = roda("Ana Bruno Carla professor")
    r.avancar()
    r.inverter()
    assert [r.avancar() for _ in range(3)] == ["Ana", "professor", "Carla"]
    r.remover("Carla")                            # era a vez dela
    assert r.atual == "Bruno", "a vez passa ao seguinte no sentido em que a roda gira"
    assert list(r) == ["Bruno", "Ana", "professor"] and len(r) == 3
    frente, _ = setas(r)
    assert frente == ["Bruno", "professor", "Ana"]


# ---------- limites ----------

def test_dois_jogadores():
    r = roda("Ana Bruno")
    r.inverter()
    assert [r.avancar() for _ in range(3)] == ["Bruno", "Ana", "Bruno"]


def test_um_jogador_aponta_para_ele_mesmo_nos_dois_sentidos():
    r = roda("Ana")
    assert r._atual.proximo is r._atual and r._atual.anterior is r._atual
    assert r.avancar() == "Ana"
    r.inverter()
    assert r.avancar() == "Ana"
    r.remover("Ana")
    assert len(r) == 0 and list(r) == [] and r._atual is None
    r.inserir("Bruno")
    assert r.atual == "Bruno" and setas(r) == (["Bruno"], ["Bruno"])


def test_sair_quem_joga_por_ultimo_nos_dois_sentidos():
    r = roda("Ana Bruno Carla")
    r.remover("Carla")                            # o último no sentido horário
    assert setas(r) == (["Ana", "Bruno"], ["Ana", "Bruno"]) and r.atual == "Ana"
    r.inserir("Carla")
    r.inverter()                                  # agora o último da volta é o Bruno
    r.remover("Bruno")
    assert r.atual == "Ana" and list(r) == ["Ana", "Carla"]
    assert setas(r)[0] == ["Ana", "Carla"]


def test_mil_jogadores_e_mil_inversoes():
    r = RodaDupla(range(1000))
    for i in range(1000):
        r.inverter()
        r.avancar()
    assert r.atual == 0, "ida e volta, mil vezes: a vez termina onde começou"
    frente, tras = setas(r)
    assert frente == list(range(1000)) and len(r) == 1000
    assert tras == [0] + list(range(999, 0, -1))


# ---------- inválidos ----------

def test_roda_vazia():
    r = RodaDupla()
    with pytest.raises(RodaVazia):
        r.avancar()
    with pytest.raises(RodaVazia):
        r.atual
    with pytest.raises(RodaVazia):
        r.remover("Ana")
    r.inverter()                                  # numa roda vazia, inverter não quebra nada
    assert list(r) == [] and len(r) == 0


def test_remover_quem_nao_esta_nao_mexe_na_roda():
    r = roda("Ana Bruno Carla")
    r.inverter()
    with pytest.raises(ValueError):
        r.remover("professor")
    assert r.atual == "Ana" and list(r) == ["Ana", "Carla", "Bruno"] and len(r) == 3
    assert setas(r)[0] == ["Ana", "Bruno", "Carla"]


def test_remover_duas_vezes():
    r = roda("Ana Bruno Carla")
    r.remover("Bruno")
    with pytest.raises(ValueError):
        r.remover("Bruno")
    assert setas(r)[0] == ["Ana", "Carla"] and len(r) == 2
