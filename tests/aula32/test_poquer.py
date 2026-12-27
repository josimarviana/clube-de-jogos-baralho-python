"""Aula 32. O último jogo da mesa: o pote em camadas e o Pôquer jogável."""
import random
from collections import Counter

import pytest
from apoio import cs, partida_aleatoria
from contrato import Jogada, JogadaIlegal, Motor

from baralho.cartas import novo_baralho
from baralho.poquer import REGRAS, Poquer, chance_de_vencer, potes

PADRAO = REGRAS["padrao"]


@pytest.fixture(params=list(REGRAS))
def regras(request):
    return REGRAS[request.param]


def joga(m, *tipos):
    """Quem tem a vez faz cada uma destas jogadas: "pagar", "apostar 60"..."""
    for texto in tipos:
        m.jogar(Jogada.de_texto(texto, m.vez()))


def ate(m, fase):
    """Todos pagam ou passam até a fase com esse nome."""
    while m.visao(0).extras["fase"] != fase:
        tipos = {j.tipo for j in m.jogadas_legais()}
        joga(m, "passar" if "passar" in tipos else "pagar")
    return m


def no_river(maos, mesa, investido, fichas):
    """Uma mão no river, com estas cartas e fichas; falta só todos passarem."""
    m = ate(Poquer(PADRAO, 1, jogadores=len(maos)), "river")
    m.maos = [cs(t) for t in maos]
    m.mesa = cs(mesa)
    usadas = {*m.mesa, *(c for mao in m.maos for c in mao)}
    m.monte = [c for c in novo_baralho() if c not in usadas]
    m.investido, m.fichas = list(investido), list(fichas)
    return m


def todos_passam(m):
    joga(m, *["passar"] * len(m.jogadores()))
    return [f + i for f, i in zip(m.fichas, m.investido)]     # a mão seguinte já pôs os blinds


# ---------- potes ----------

@pytest.mark.parametrize("investido, ativos, camadas", [
    ([100, 100], [0, 1], [(200, [0, 1])]),
    ([50, 200, 200], [0, 1, 2], [(150, [0, 1, 2]), (300, [1, 2])]),
    ([50, 120, 300, 300], [0, 1, 2, 3], [(200, [0, 1, 2, 3]), (210, [1, 2, 3]), (360, [2, 3])]),
    ([20, 100, 100], [1, 2], [(60, [1, 2]), (160, [1, 2])]),          # quem correu deixa as fichas
    ([50, 200], [0, 1], [(100, [0, 1]), (150, [1])]),                  # o que ninguém cobriu volta
    ([50, 50, 80], [0, 1], [(150, [0, 1]), (30, [2])]),                # só quem correu chegou ali
    ([0, 40, 40], [1, 2], [(80, [1, 2])]),
    ([0, 0], [0, 1], []),
])
def test_potes(investido, ativos, camadas):
    assert potes(investido, ativos) == camadas


def test_nenhuma_ficha_some_nas_camadas():
    rng = random.Random(32)
    for _ in range(300):
        n = rng.randint(2, 9)
        investido = [rng.choice([0, 10, 20, 50, 75, 300]) for _ in range(n)]
        ativos = sorted(rng.sample(range(n), rng.randint(1, n)))
        antes = list(investido)
        camadas = potes(investido, ativos)
        assert sum(fichas for fichas, _ in camadas) == sum(investido)
        assert all(quem and fichas > 0 for fichas, quem in camadas)
        assert investido == antes


# ---------- a mão começa ----------

@pytest.mark.parametrize("n", [1, 10])
def test_de_dois_a_nove(regras, n):
    with pytest.raises(ValueError):
        Poquer(regras, 0, jogadores=n)


def test_comeco_com_quatro(regras):
    m = Poquer(regras, 5, jogadores=4)
    assert isinstance(m, Motor)
    assert [len(mao) for mao in m.maos] == [2, 2, 2, 2] and m.mesa == [] and len(m.monte) == 44
    assert m.investido == [0, 10, 20, 0]          # os dois depois do botão
    assert m.fichas == [1000, 990, 980, 1000]
    assert m.vez() == 3


def test_com_dois_o_botao_paga_o_menor_e_fala_primeiro(regras):
    m = Poquer(regras, 5, jogadores=2)
    assert m.investido == [10, 20] and m.vez() == 0


# ---------- a rodada de apostas ----------

def test_as_cartas_abrem_tres_uma_uma(regras):
    m = Poquer(regras, 6, jogadores=3)
    assert [len(ate(m, fase).mesa) for fase in ("flop", "turn", "river")] == [3, 4, 5]


def test_o_blind_maior_ainda_fala(regras):
    m = Poquer(regras, 6, jogadores=3)
    joga(m, "pagar", "pagar")
    assert m.visao(0).extras["fase"] == "pre-flop" and m.vez() == 2
    joga(m, "passar")
    assert m.visao(0).extras["fase"] == "flop"


def test_depois_do_flop_fala_quem_vem_depois_do_botao(regras):
    m = ate(Poquer(regras, 6, jogadores=4), "flop")
    assert m.vez() == 1


def test_quem_ja_pagou_responde_ao_aumento(regras):
    m = Poquer(regras, 6, jogadores=3)
    joga(m, "pagar", "pagar", "apostar 40")
    assert m.faltam == {0, 1} and m.vez() == 0
    joga(m, "pagar", "correr")
    assert m.visao(0).extras["fase"] == "flop" and m.vez() == 2


def test_quem_apostou_nao_responde_a_si_mesmo(regras):
    m = ate(Poquer(regras, 6, jogadores=2), "flop")
    joga(m, "apostar 20", "pagar")
    assert m.visao(0).extras["fase"] == "turn"


def test_o_aumento_minimo_e_o_ultimo_aumento():
    m = Poquer(PADRAO, 6, jogadores=3)
    eu = m.vez()
    assert not m.eh_legal(Jogada(eu, "apostar", valor=39)) and m.eh_legal(Jogada(eu, "apostar", valor=40))
    joga(m, "apostar 100")                                       # aumentou 80: o próximo vai a 180
    eu = m.vez()
    assert not m.eh_legal(Jogada(eu, "apostar", valor=179)) and m.eh_legal(Jogada(eu, "apostar", valor=180))
    assert m.eh_legal(Jogada(eu, "apostar", valor=1000)) and not m.eh_legal(Jogada(eu, "apostar", valor=1001))


def test_limite_fixo_tem_um_valor_so_e_quatro_apostas():
    m = Poquer(REGRAS["limite-fixo"], 6, jogadores=2)
    for valor in (40, 60, 80):
        assert [j.valor for j in m.jogadas_legais() if j.tipo == "apostar"] == [valor]
        joga(m, f"apostar {valor}")
    assert {j.tipo for j in m.jogadas_legais()} == {"correr", "pagar"}


@pytest.mark.parametrize("texto", ["passar", "pagar 7♥", "apostar 5", "trucar"])
def test_jogada_ilegal_nao_muda_nada(regras, texto):
    m = Poquer(regras, 6, jogadores=3)
    antes = m.visao(m.vez())
    with pytest.raises(JogadaIlegal):
        joga(m, texto)
    assert m.visao(m.vez()) == antes and m.historico == ()


def test_fora_da_vez_e_pagar_sem_aposta(regras):
    m = Poquer(regras, 6, jogadores=3)
    assert not m.eh_legal(Jogada(1, "pagar"))
    ate(m, "flop")
    assert not m.eh_legal(Jogada(m.vez(), "pagar"))


# ---------- quem leva ----------

def test_correr_entrega_o_pote_e_o_botao_anda(regras):
    m = Poquer(regras, 4, jogadores=2)
    joga(m, "correr")
    assert [f + i for f, i in zip(m.fichas, m.investido)] == [990, 1010]
    assert m.botao == 1 and m.mesa == []


def test_a_melhor_de_sete_leva():
    m = no_river(["A♠ A♥", "8♦ 7♦"], "8♣ 3♦ K♠ 7♥ 2♣", [100, 100], [900, 900])
    assert todos_passam(m) == [900, 1100]


def test_empate_divide_cada_camada():
    m = no_river(["2♣ 3♣", "2♥ 3♥", "4♣ 5♣"], "10♠ J♠ Q♠ K♠ A♠", [67, 67, 66], [900, 900, 900])
    # 200 fichas: 198 dão 66 a cada um; a camada de cima (2) é só de 0 e 1
    assert todos_passam(m) == [967, 967, 966]


def test_a_sobra_vai_para_o_primeiro_depois_do_botao():
    m = no_river(["2♣ 3♣", "2♥ 3♥", "4♣ 5♣"], "10♠ J♠ Q♠ K♠ A♠", [50, 25, 50], [900, 900, 900])
    joga(m, "correr")                                # a 1 corre e deixa 25: são 125 para 2 e 0
    m.botao = 1
    joga(m, "passar", "passar")
    assert [f + i for f, i in zip(m.fichas, m.investido)] == [962, 900, 963]


def test_com_poucas_fichas_so_disputa_a_sua_camada():
    # a cadeira 0 tem a melhor mão e só pôs 50: leva 150; os outros 300 são da segunda melhor
    m = no_river(["A♠ A♥", "K♦ K♥", "Q♦ Q♥"], "8♣ 3♦ 4♠ 7♥ 2♣", [50, 200, 200], [1, 500, 500])
    assert todos_passam(m) == [151, 800, 500]


def test_tudo_apostado_abre_a_mesa_sem_perguntar():
    m = Poquer(PADRAO, 7, jogadores=2)
    joga(m, "apostar 1000", "pagar")
    s = m.situacao()
    assert s.terminou or sum(m.investido) == 30      # alguém levou tudo, ou empatou e veio outra mão
    assert sum(m.fichas) + sum(m.investido) == 2000


def test_quem_ficou_sem_fichas_sai_da_roda():
    m = no_river(["A♠ A♥", "K♦ K♥", "Q♦ Q♥"], "8♣ 3♦ 4♠ 7♥ 2♣", [500, 500, 500], [900, 600, 0])
    m.faltam.discard(2)
    joga(m, "passar", "passar")
    assert m.maos[2] == [] and not m.ativo[2] and not m.situacao().terminou
    vistas = set()
    for _ in range(12):
        vistas.add(m.vez())
        tipos = {j.tipo for j in m.jogadas_legais()}
        joga(m, "passar" if "passar" in tipos else "pagar")
    assert vistas == {0, 1}


def test_acaba_quando_um_so_tem_fichas():
    for semente in range(20):
        m = Poquer(PADRAO, semente, jogadores=2)
        joga(m, "apostar 1000", "pagar")
        s = m.situacao()
        if s.terminou:
            break
    assert sorted(s.placar.values()) == [0, 2000]
    assert s.vencedores == (max(s.placar, key=s.placar.get),)
    assert m.jogadas_legais() == []
    m.desfazer()
    assert not m.situacao().terminou


# ---------- o que cada um vê ----------

def test_a_visao_conta_as_cartas_dos_outros_e_nao_diz_quais(regras):
    m = ate(Poquer(regras, 8, jogadores=3), "flop")
    v = m.visao(1)
    assert v.mao == tuple(m.maos[1]) and v.cartas_dos_outros == {0: 2, 2: 2}
    assert v.mesa == {"mesa": tuple(m.mesa), "monte": (None,) * len(m.monte)}
    assert v.extras["pote"] == 60 and v.placar == {0: 980, 1: 980, 2: 980}


def test_a_chance_sai_so_do_que_a_pessoa_ve(regras):
    v = Poquer(regras, 2, jogadores=2).visao(0)
    chance = chance_de_vencer(list(v.mao), list(v.mesa["mesa"]), 1, random.Random(9), 300)
    assert 0.1 < chance < 0.9


def test_amostra_que_ve_carta_fechada(regras):
    m = Poquer(regras, 3, jogadores=3)
    rng = random.Random(0)
    outras = set()
    for _ in range(20):
        a = m.amostrar(0, rng)
        assert a.visao(0) == m.visao(0)                 # o que o jogador 0 vê não muda
        assert Counter(a.cartas_em_jogo()) == Counter(novo_baralho())
        outras.add(tuple(a.maos[1]))
    assert len(outras) > 1                              # as cartas fechadas dos outros mudam


@pytest.mark.parametrize("jogadores", [2, 5])
def test_partidas_aleatorias(regras, jogadores):
    for semente in range(3):
        fim = partida_aleatoria(Poquer(regras, semente, jogadores=jogadores), semente, limite=200)
        v = fim.visao(0)
        assert sum(v.placar.values()) + v.extras["pote"] == jogadores * regras.fichas
