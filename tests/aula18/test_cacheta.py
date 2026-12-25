"""Aula 18. A Cacheta inteira: comprar, descartar e bater, com 9 ou 10 cartas.

Os testes usam só o que o motor mostra (jogadas_legais, vez, visao, situacao). Os de regra
jogam partidas em que cada um guarda as cartas que combinam, para que alguém bata.
"""
import random
from collections import Counter

import pytest
from apoio import partida_aleatoria

from contrato import Carta, Jogada, JogadaIlegal, VALORES
from baralho.cacheta import REGRAS, Cacheta
from baralho.jogos import bate


@pytest.fixture(params=list(REGRAS))
def regras(request):
    return REGRAS[request.param]


def combinam(carta: Carta, mao) -> int:
    """Quantas cartas da mão ajudam esta: mesmo valor em outro naipe, ou perto no mesmo naipe."""
    if carta.valor == "*":
        return 99
    n = VALORES.index(carta.valor)
    return sum(1 for o in set(mao) if o != carta and o.valor != "*"
               and (o.valor == carta.valor
                    or o.naipe == carta.naipe and abs(VALORES.index(o.valor) - n) <= 2))


def escolher(m):
    """Bate se pode; compra do monte; descarta a carta que menos combina."""
    legais = m.jogadas_legais()
    batidas = [j for j in legais if j.tipo == "bater"]
    if batidas:
        return batidas[0]
    if legais[0].tipo == "comprar":
        return next(j for j in legais if j.origem == "monte")
    mao = m.visao(m.vez()).mao
    return min(legais, key=lambda j: combinam(j.cartas[0], mao))


def ate_alguem_bater(regras, sementes=range(8), jogadores=3):
    """Entrega (motor, batida) logo antes de cada batida."""
    for semente in sementes:
        m = Cacheta(regras, semente, jogadores)
        while not m.situacao().terminou:
            jogada = escolher(m)
            if jogada.tipo == "bater":
                yield m, jogada
                break
            m.jogar(jogada)


def comprar(m, origem="monte"):
    m.jogar(Jogada(m.vez(), "comprar", origem=origem))


# ---------- normais ----------

@pytest.mark.parametrize("nome, cartas, coringas", [("padrao", 9, 0), ("dez-cartas", 10, 0), ("com-coringas", 9, 2)])
def test_o_comeco_da_partida(nome, cartas, coringas):
    m = Cacheta(REGRAS[nome], 0, jogadores=3)
    v = m.visao(0)
    assert m.jogadores() == (0, 1, 2) and m.vez() == 0 and not m.situacao().terminou
    assert len(v.mao) == cartas and v.cartas_dos_outros == {1: cartas, 2: cartas}
    assert len(v.mesa["lixo"]) == 1 and v.mesa["lixo"][0] is not None
    assert len(m.cartas_em_jogo()) == 104 + coringas
    assert set(m.jogadas_legais()) == {Jogada(0, "comprar", origem="monte"), Jogada(0, "comprar", origem="lixo")}


def test_comprar_do_lixo_traz_a_carta_de_cima():
    m = Cacheta(semente=1)
    for _ in range(4):                      # o lixo passa a ter cinco cartas
        comprar(m)
        m.jogar(next(j for j in m.jogadas_legais() if j.tipo == "descartar"))
    lixo, antes = m.visao(0).mesa["lixo"], Counter(m.visao(0).mao)
    comprar(m, "lixo")
    v = m.visao(0)
    assert Counter(v.mao) - antes == Counter([lixo[-1]]) and v.mesa["lixo"] == lixo[:-1]
    assert m.vez() == 0, "quem comprou ainda precisa descartar"


def test_descartar_poe_no_lixo_e_passa_a_vez():
    m = Cacheta(semente=1, jogadores=3)
    for quem in (0, 1, 2, 0):
        assert m.vez() == quem
        comprar(m)
        jogada = next(j for j in m.jogadas_legais() if j.tipo == "descartar")
        m.jogar(jogada)
        v = m.visao(quem)
        assert len(v.mao) == 9 and v.mesa["lixo"][-1] == jogada.cartas[0]


def test_bate_quem_fica_com_a_mao_em_tres_jogos(regras):
    vistas = 0
    for m, batida in ate_alguem_bater(regras):
        quem = m.vez()
        m.jogar(batida)
        s = m.situacao()
        assert s.terminou and s.vencedores == (quem,) and s.placar[quem] == 1
        assert sum(s.placar.values()) == 1 and m.jogadas_legais() == []
        v = m.visao(quem)
        assert len(v.mao) == regras.cartas_na_mao and bate(list(v.mao))
        assert v.mesa["lixo"][-1] == batida.cartas[0], "a décima carta vai para o lixo"
        vistas += 1
    assert vistas >= 4


def test_a_batida_so_aparece_quando_vale(regras):
    """Em cada descarte: "bater X" está na lista exatamente quando a mão sem X bate."""
    vistas = 0
    for m, _ in ate_alguem_bater(regras, sementes=range(8)):
        mao = list(m.visao(m.vez()).mao)
        esperadas = set()
        for carta in set(mao):
            resto = list(mao)
            resto.remove(carta)
            if bate(resto):
                esperadas.add(carta)
        assert {j.cartas[0] for j in m.jogadas_legais() if j.tipo == "bater"} == esperadas
        assert {j.cartas[0] for j in m.jogadas_legais() if j.tipo == "descartar"} == set(mao)
        vistas += 1
    assert vistas >= 2


def test_partidas_ao_acaso_com_as_invariantes(regras):
    for semente in range(2):
        partida_aleatoria(Cacheta(regras, semente), semente, limite=100)


# ---------- limites ----------

def test_o_monte_acaba_e_ninguem_ganha():
    m = Cacheta(semente=5)
    rng = random.Random(5)
    while not m.situacao().terminou:
        m.jogar(rng.choice([j for j in m.jogadas_legais() if j.tipo != "bater" and j.origem != "lixo"]))
    s = m.situacao()
    assert s.vencedores == () and set(s.placar.values()) == {0}
    assert m.visao(0).mesa["monte"] == () and m.jogadas_legais() == []


def test_carta_repetida_aparece_uma_vez_nas_jogadas():
    vistos = 0
    for semente in range(20):
        m = Cacheta(semente=semente)
        comprar(m)
        legais = m.jogadas_legais()
        assert len(legais) == len(set(legais))
        vistos += len(set(m.visao(0).mao)) < 10
    assert vistos > 0


def test_desfazer_a_batida():
    m, batida = next(iter(ate_alguem_bater(REGRAS["padrao"])))
    m.jogar(batida)
    m.desfazer()
    assert not m.situacao().terminou and batida in m.jogadas_legais()


@pytest.mark.parametrize("jogadores", [2, 6])
def test_a_menor_e_a_maior_mesa(jogadores):
    assert Cacheta(jogadores=jogadores).jogadores() == tuple(range(jogadores))


# ---------- inválidos ----------

@pytest.mark.parametrize("jogadores", [1, 7])
def test_gente_de_menos_ou_de_mais(jogadores):
    with pytest.raises(ValueError):
        Cacheta(jogadores=jogadores)


def test_comprar_duas_vezes():
    m = Cacheta()
    comprar(m)
    with pytest.raises(JogadaIlegal):
        comprar(m)


def test_descartar_antes_de_comprar():
    m = Cacheta()
    with pytest.raises(JogadaIlegal):
        m.jogar(Jogada(0, "descartar", (m.visao(0).mao[0],), destino="lixo"))


def test_bater_sem_ter_a_mao():
    m = Cacheta(semente=0)
    comprar(m)
    carta = m.visao(0).mao[0]
    antes = m.visao(0)
    with pytest.raises(JogadaIlegal):
        m.jogar(Jogada(0, "bater", (carta,), destino="lixo"))
    assert m.visao(0) == antes, "a jogada recusada não muda nada"
