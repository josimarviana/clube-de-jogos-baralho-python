"""Aula 28. A máquina de estados das apostas: a conversa do truco."""
import copy

import pytest

from baralho.truco import REGRAS, MaquinaDoTruco, TrucoInvalido

ACOES = ("pedir", "aceitar", "correr")


def conversa(texto, regras="padrao"):
    """"0 pedir, 1 aceitar" é a dupla 0 pedindo e a dupla 1 aceitando."""
    m = MaquinaDoTruco(REGRAS[regras])
    for fala in filter(None, texto.split(", ")):
        dupla, acao = fala.split()
        getattr(m, acao)(int(dupla))
    return m


def retrato(m):
    return m.estado, m.valor, m.pedido, m.quem_pediu


def todas_as_situacoes():
    vistas, fila = {}, [MaquinaDoTruco()]
    while fila:
        m = fila.pop()
        if retrato(m) in vistas:
            continue
        vistas[retrato(m)] = m
        for acao in ACOES:
            for dupla in (0, 1):
                if m.pode(acao, dupla):
                    outra = copy.copy(m)
                    getattr(outra, acao)(dupla)
                    fila.append(outra)
    return vistas


# (a conversa até aqui, o estado, o que a dupla 0 pode, o que a dupla 1 pode)
@pytest.mark.parametrize("falas, estado, zero, um", [
    ("", "calada", {"pedir"}, {"pedir"}),
    ("0 pedir", "pedida", set(), {"pedir", "aceitar", "correr"}),
    ("0 pedir, 1 pedir", "pedida", {"pedir", "aceitar", "correr"}, set()),
    ("0 pedir, 1 aceitar", "aceita", set(), {"pedir"}),
    ("0 pedir, 1 aceitar, 1 pedir", "pedida", {"pedir", "aceitar", "correr"}, set()),
    ("0 pedir, 1 correr", "encerrada", set(), set()),
    ("0 pedir, 1 pedir, 0 pedir, 1 pedir", "pedida", {"aceitar", "correr"}, set()),
    ("0 pedir, 1 pedir, 0 pedir, 1 pedir, 0 aceitar", "aceita", set(), set()),
])
def test_quem_pode_o_que(falas, estado, zero, um):
    m = conversa(falas)
    assert m.estado == estado
    assert {a for a in ACOES if m.pode(a, 0)} == zero
    assert {a for a in ACOES if m.pode(a, 1)} == um


def test_a_escada():
    m = MaquinaDoTruco()
    assert (m.valor, m.pedido) == (1, None)
    assert [m.pedir(0), m.pedir(1), m.pedir(0), m.pedir(1)] == [3, 6, 9, 12]
    m.aceitar(0)
    assert (m.valor, m.pedido) == (12, None)


def test_a_mao_que_vale_2_tambem_vai_a_3():
    m = MaquinaDoTruco(REGRAS["mao-vale-2"])
    assert m.valor == 2 and m.pedir(1) == 3
    assert m.correr(0) == 2


@pytest.mark.parametrize("aumentos, ganha", [(1, 1), (2, 3), (3, 6), (4, 9)])
def test_quem_corre_paga_o_de_antes(aumentos, ganha):
    m = MaquinaDoTruco()
    for k in range(aumentos):
        m.pedir(k % 2)
    assert m.valor == ganha
    assert m.correr(aumentos % 2) == ganha
    assert (m.estado, m.valor, m.pedido) == ("encerrada", ganha, None)


def test_enquanto_ninguem_responde_a_mao_vale_o_de_antes():
    m = conversa("0 pedir")
    assert (m.valor, m.pedido) == (1, 3)


def test_aceitar_nao_devolve_a_palavra_a_quem_pediu():
    m = conversa("0 pedir, 1 aceitar")
    with pytest.raises(TrucoInvalido):
        m.pedir(0)
    assert m.pedir(1) == 6


def test_a_mao_trancada_nao_ouve_ninguem():
    m = MaquinaDoTruco(mao_de_onze=True)
    assert m.estado == "trancada"
    for acao in ACOES:
        for dupla in (0, 1):
            assert not m.pode(acao, dupla)
            with pytest.raises(TrucoInvalido):
                getattr(m, acao)(dupla)


def test_a_conversa_inteira_tem_25_situacoes():
    vistas = todas_as_situacoes()
    assert len(vistas) == 25
    assert {e for e, *_ in vistas} == {"calada", "pedida", "aceita", "encerrada"}
    assert {v for _, v, *_ in vistas} == {1, 3, 6, 9, 12}


def test_o_que_nao_pode_e_recusado_e_nao_muda_nada():
    recusas = 0
    for m in todas_as_situacoes().values():
        for acao in ACOES:
            for dupla in (0, 1):
                if not m.pode(acao, dupla):
                    antes = retrato(m)
                    with pytest.raises(TrucoInvalido):
                        getattr(m, acao)(dupla)
                    assert retrato(m) == antes, f"{acao} foi recusado e mesmo assim mudou a máquina"
                    recusas += 1
    assert recusas == 25 * 6 - 30          # só 30 das 150 falas valem
