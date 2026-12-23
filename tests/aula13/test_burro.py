"""Aula 13. O Burro inteiro: seguir o naipe, comprar, a vaza e a roda de quem tem cartas.

Os testes usam só o que o motor mostra a todos (jogadas_legais, vez, visao, situacao).
Os de regra jogam partidas ao acaso e conferem a regra em cada lance em que ela vale,
contando os lances para garantir que a situação apareceu.
"""
import random

import pytest
from apoio import assinatura, c, partida_aleatoria

from contrato import Jogada, JogadaIlegal
from baralho.burro import REGRAS, Burro, forca_no_burro


@pytest.fixture(params=list(REGRAS))
def regras(request):
    return REGRAS[request.param]


def lances(regras, partidas=30, jogadores=(3, 4, 6)):
    """Joga partidas ao acaso e entrega, antes de cada jogada, o motor e a jogada escolhida."""
    for n in jogadores:
        for semente in range(partidas):
            m = Burro(regras, semente, jogadores=n)
            rng = random.Random(semente)
            while not m.situacao().terminou:
                jogada = rng.choice(m.jogadas_legais())
                yield m, jogada
                m.jogar(jogada)


def naipe_da_vaza(m):
    vaza = m.visao(m.vez()).mesa["vaza"]
    return vaza[0].naipe if vaza else None


# ---------- normais ----------

def test_o_comeco_da_partida():
    m = Burro(REGRAS["padrao"], 0, jogadores=4)
    v = m.visao(0)
    assert m.vez() == 0 and len(v.mao) == 5
    assert v.cartas_dos_outros == {1: 5, 2: 5, 3: 5}
    assert len(v.mesa["monte"]) == 52 - 4 * 5 and v.mesa["vaza"] == ()
    assert m.jogadas_legais() == [Jogada(0, "jogar", (carta,)) for carta in v.mao], \
        "quem sai joga qualquer carta"


def test_a_forca_dentro_do_naipe():
    assert forca_no_burro(c("A♥")) > forca_no_burro(c("K♥")) > forca_no_burro(c("10♥"))
    assert forca_no_burro(c("2♣")) == 0 and forca_no_burro(c("A♣")) == 12
    assert forca_no_burro(c("10♠")) > forca_no_burro(c("9♠")), "o 10 vale pelo número, não pelo texto"


def test_quem_tem_o_naipe_segue_o_naipe(regras):
    vistos = 0
    for m, _ in lances(regras):
        naipe, mao = naipe_da_vaza(m), m.visao(m.vez()).mao
        if naipe and any(carta.naipe == naipe for carta in mao):
            legais = m.jogadas_legais()
            assert {j.cartas[0] for j in legais} == {k for k in mao if k.naipe == naipe}
            assert all(j.tipo == "jogar" for j in legais)
            vistos += 1
    assert vistos > 100


def test_quem_nao_tem_o_naipe_compra_e_continua_com_a_vez():
    vistos = 0
    for m, jogada in lances(REGRAS["padrao"]):
        naipe, v = naipe_da_vaza(m), m.visao(m.vez())
        if naipe and v.mesa["monte"] and all(k.naipe != naipe for k in v.mao):
            assert m.jogadas_legais() == [Jogada(m.vez(), "comprar")]
            quem = m.vez()
            m2 = m.copiar()
            m2.jogar(jogada)
            assert m2.vez() == quem, "comprar não passa a vez"
            assert len(m2.visao(quem).mao) == len(v.mao) + 1
            vistos += 1
    assert vistos > 50


def test_a_maior_do_naipe_leva_a_vaza_e_sai_na_proxima(regras):
    vistos = 0
    for m, jogada in lances(regras):
        antes = m.visao(m.vez())
        depois = m.copiar()
        depois.jogar(jogada)
        if depois.situacao().terminou or depois.visao(0).mesa["vaza"] or not antes.mesa["vaza"]:
            continue
        # a jogada fechou a vaza: quem jogou a maior do naipe sai na próxima
        cartas, quem = antes.mesa["vaza"], antes.extras["vaza_de"]
        if jogada.tipo == "jogar":
            cartas, quem = cartas + jogada.cartas, quem + (jogada.jogador,)
        naipe, n = cartas[0].naipe, len(m.jogadores())
        maior = max((forca_no_burro(k), j) for k, j in zip(cartas, quem) if k.naipe == naipe)[1]
        com_cartas = [j for j in range(n) if depois.visao(j).mao]
        esperado = next(j % n for j in range(maior, maior + n) if j % n in com_cartas)
        assert depois.vez() == esperado, "a vez é de quem levou a vaza (ou do seguinte com cartas)"
        vistos += 1
    assert vistos > 100


def test_quem_fica_sem_cartas_sai_da_roda(regras):
    vistos = 0
    for m, _ in lances(regras):
        assert m.visao(m.vez()).mao, "a vez nunca cai em quem já está sem cartas"
        vistos += 1
    assert vistos > 1000


# ---------- limites ----------

def test_compra_uma_e_passa():
    vistos = 0
    for m, jogada in lances(REGRAS["compra-uma"]):
        if jogada.tipo != "comprar":
            continue
        depois = m.copiar()
        depois.jogar(jogada)
        naipe = naipe_da_vaza(depois)
        if all(k.naipe != naipe for k in depois.visao(depois.vez()).mao):
            assert depois.jogadas_legais() == [Jogada(m.vez(), "passar")], \
                "na regra compra-uma, quem comprou e não achou o naipe passa"
            vistos += 1
    assert vistos > 20


def test_sem_monte_passa():
    vistos = 0
    for m, _ in lances(REGRAS["padrao"]):
        naipe, v = naipe_da_vaza(m), m.visao(m.vez())
        if naipe and not v.mesa["monte"] and all(k.naipe != naipe for k in v.mao):
            assert m.jogadas_legais() == [Jogada(m.vez(), "passar")]
            vistos += 1
    assert vistos > 20


@pytest.mark.parametrize("jogadores", [3, 4, 6])
def test_partidas_aleatorias(regras, jogadores):
    for semente in range(3):
        fim = partida_aleatoria(Burro(regras, semente, jogadores=jogadores), semente, limite=400)
        s = fim.situacao()
        assert s.terminou, "o Burro sempre acaba"
        if s.vencedores:
            assert len(s.vencedores) == jogadores - 1 and fim.burro() not in s.vencedores
            assert fim.visao(fim.burro()).mao, "o burro é quem ficou com cartas"
        assert fim.jogadas_legais() == []


# ---------- inválidos ----------

def test_numero_de_jogadores_fora_da_regra(regras):
    for n in (2, 7):
        with pytest.raises(ValueError):
            Burro(regras, 0, jogadores=n)


def test_jogada_fora_do_naipe_e_recusada():
    m = Burro(REGRAS["padrao"], 1, jogadores=4)
    m.jogar(m.jogadas_legais()[0])
    naipe = naipe_da_vaza(m)
    fora = [k for k in m.visao(m.vez()).mao if k.naipe != naipe]
    tem = any(k.naipe == naipe for k in m.visao(m.vez()).mao)
    assert fora and tem, "a semente 1 dá ao segundo jogador cartas do naipe e de fora dele"
    antes = assinatura(m)
    with pytest.raises(JogadaIlegal):
        m.jogar(Jogada(m.vez(), "jogar", (fora[0],)))
    with pytest.raises(JogadaIlegal):
        m.jogar(Jogada((m.vez() + 1) % 4, "comprar"))
    assert assinatura(m) == antes, "a jogada recusada não muda nada"
