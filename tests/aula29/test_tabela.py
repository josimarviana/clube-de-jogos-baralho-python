"""Aula 29. A tabela hash feita à mão: gavetas, colisões e o crescimento."""
import random

import pytest
from apoio import c

from baralho.tabela import TabelaHash


class Teimosa:
    """Uma chave que cai sempre na mesma gaveta, e que conta as comparações."""
    comparacoes = 0

    def __init__(self, nome):
        self.nome = nome

    def __hash__(self):
        return 3

    def __eq__(self, outra):
        Teimosa.comparacoes += 1
        return isinstance(outra, Teimosa) and self.nome == outra.nome


def pares(t):
    return sorted(par for gaveta in t.gavetas for par in gaveta)


def test_comeca_vazia_com_oito_gavetas():
    t = TabelaHash()
    assert len(t) == 0 and t.gavetas == [[], [], [], [], [], [], [], []]
    assert list(t) == []


@pytest.mark.parametrize("quantas", [0, -1])
def test_sem_gaveta_nao_ha_tabela(quantas):
    with pytest.raises(ValueError):
        TabelaHash(quantas)


def test_guarda_e_acha():
    t = TabelaHash()
    t.guardar((3, 2), "full house")
    t.guardar((4, 1), "quadra")
    assert t.buscar((3, 2)) == "full house" and t.buscar((4, 1)) == "quadra"
    assert len(t) == 2 and set(t) == {(3, 2), (4, 1)}


def test_guardar_de_novo_troca_o_valor():
    t = TabelaHash()
    t.guardar("7", 1)
    t.guardar("7", 2)
    assert t.buscar("7") == 2 and len(t) == 1 and pares(t) == [("7", 2)]


def test_o_que_nao_esta():
    t = TabelaHash()
    t.guardar("7", 1)
    assert t.buscar("8") is None and t.buscar("8", 0) == 0
    assert "7" in t and "8" not in t
    assert len(t) == 1 and pares(t) == [("7", 1)]              # perguntar não guarda nada


def test_o_valor_pode_ser_zero_ou_nada():
    t = TabelaHash()
    t.guardar("7", 0)
    t.guardar("8", None)
    assert t.buscar("7", 99) == 0 and t.buscar("8", 99) is None
    assert "7" in t and "8" in t


def test_cada_par_na_gaveta_do_seu_hash():
    t = TabelaHash(5)
    assert [t.posicao(n) for n in (0, 4, 5, 13)] == [0, 4, 0, 3]
    t.guardar(13, "treze")
    assert t.gavetas == [[], [], [], [(13, "treze")], []]
    assert 0 <= t.posicao(-7) < 5


def test_colisao_duas_chaves_na_mesma_gaveta():
    t = TabelaHash()
    t.guardar(2, "dois")
    t.guardar(10, "dez")                                       # 10 % 8 também é 2
    assert t.gavetas[2] == [(2, "dois"), (10, "dez")]
    assert t.buscar(2) == "dois" and t.buscar(10) == "dez"
    assert t.buscar(18) is None and 18 not in t                # a gaveta tem gente, mas não é ele


def test_todas_na_mesma_gaveta_ainda_funciona():
    t = TabelaHash()
    nomes = [str(n) for n in range(40)]
    for n in nomes:
        t.guardar(Teimosa(n), n)
    assert [t.buscar(Teimosa(n)) for n in nomes] == nomes
    assert len(t) == 40 and max(len(g) for g in t.gavetas) == 40


def test_so_procura_na_gaveta_da_chave():
    t = TabelaHash()
    for n in (0, 9, 1, 10):
        t.guardar(n, "x")
    t.guardar(Teimosa("a"), "a")
    Teimosa.comparacoes = 0
    assert t.buscar(Teimosa("a")) == "a"
    assert Teimosa.comparacoes == 1                            # 0, 9, 1 e 10 nem foram olhados


def test_tirar():
    t = TabelaHash()
    for n in (2, 10, 18):
        t.guardar(n, str(n))
    assert t.tirar(10) == "10"
    assert t.gavetas[2] == [(2, "2"), (18, "18")] and len(t) == 2
    assert 10 not in t and t.buscar(18) == "18"


def test_tirar_o_que_nao_esta():
    t = TabelaHash()
    t.guardar(2, "2")
    with pytest.raises(KeyError):
        t.tirar(10)
    assert len(t) == 1


def test_cresce_quando_ha_mais_pares_que_gavetas():
    t = TabelaHash(4)
    for n in range(4):
        t.guardar(n, n)
    assert len(t.gavetas) == 4
    t.guardar(3, "de novo")                                    # trocar o valor não enche
    assert len(t.gavetas) == 4
    t.guardar(4, 4)
    assert len(t.gavetas) == 8 and len(t) == 5


def test_ao_crescer_os_pares_mudam_de_gaveta():
    t = TabelaHash(2)
    for n in (1, 3, 5):
        t.guardar(n, str(n))
    assert t.gavetas == [[], [(1, "1"), (5, "5")], [], [(3, "3")]]
    assert [t.buscar(n) for n in (1, 3, 5)] == ["1", "3", "5"]


def test_com_mil_chaves_as_gavetas_ficam_curtas():
    t = TabelaHash()
    for n in range(1000):
        t.guardar((n, n * n), n)
    assert len(t.gavetas) == 1024 and len(t) == 1000
    assert max(len(g) for g in t.gavetas) <= 12
    assert all(t.buscar((n, n * n)) == n for n in range(1000))


def test_uma_carta_serve_de_chave_e_uma_lista_nao():
    t = TabelaHash()
    t.guardar(c("7♥"), "sete")
    assert t.buscar(c("7♥")) == "sete"                         # outra carta, igual à primeira
    with pytest.raises(TypeError):
        t.guardar(["7", "♥"], "sete")
    with pytest.raises(TypeError):
        ["7", "♥"] in t


def test_faz_o_mesmo_que_o_dicionario():
    rng, t, d = random.Random(29), TabelaHash(1), {}
    for _ in range(5000):
        k, v = rng.randrange(300), rng.random()
        if rng.random() < 0.6:
            t.guardar(k, v)
            d[k] = v
        elif k in d:
            assert t.tirar(k) == d.pop(k)
        assert len(t) == len(d) and (k in t) == (k in d) and t.buscar(k, "não") == d.get(k, "não")
    assert sorted(t) == sorted(d) and pares(t) == sorted(d.items())
