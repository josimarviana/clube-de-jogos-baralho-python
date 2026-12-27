"""A mesa do Pôquer sem janela e sem motor: a régua, o preço, o fim da mão e quem está do outro lado."""
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

RAIZ = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(RAIZ / "gui"), str(RAIZ / "contracts")]

import aposta  # noqa: E402
from aposta import (REGUA, Apostador, Cena, Fim, RoteiroPoquer, acabou, agir, cena, dizer, dizer_ganhos,  # noqa: E402
                    lances, lugar_de, valor_em)
from contrato import Carta, Jogada, Situacao, Visao  # noqa: E402
from conversa import RESPIRO  # noqa: E402

ESQUERDA, DIREITA = REGUA


def cs(texto):
    return tuple(Carta.de_texto(t) for t in texto.split())


def mesa(**muda):
    """No flop: o Bruno apostou 40, e a Carla já correu."""
    base = dict(mao=cs("8♥ 8♦"), ativos=(True, True, False, True), mesa=cs("10♠ 9♠ 3♠"), fichas=(900, 860, 980, 900),
                apostado=(0, 40, 0, 0), investido=(100, 140, 20, 100), botao=3, maior=40)
    return Cena(**{**base, **muda})


# ---------- a régua ----------

def test_as_pontas_da_regua_sao_exatas_mesmo_sem_numero_redondo():
    assert valor_em(ESQUERDA, 25, 985) == 25 and valor_em(DIREITA, 25, 985) == 985


def test_fora_da_regua_vale_a_ponta():
    assert valor_em(ESQUERDA - 80, 40, 1000) == 40 and valor_em(DIREITA + 80, 40, 1000) == 1000


def test_a_esquerda_da_regua_nao_ha_numero_negativo():
    assert valor_em(ESQUERDA - 400, 0, 1000) == 0 and valor_em(ESQUERDA - 400, 20, 1000) == 20


def test_no_meio_a_regua_anda_de_dez_em_dez():
    vistos = {valor_em(x, 25, 985) for x in range(ESQUERDA + 1, DIREITA)}
    assert all(v % 10 == 0 or v in (25, 985) for v in vistos) and len(vistos) > 90


def test_a_regua_nunca_passa_dos_limites_nem_anda_para_tras():
    for minimo, tudo in ((20, 1000), (25, 985), (40, 47), (31, 33), (60, 60)):
        valores = [valor_em(x, minimo, tudo) for x in range(ESQUERDA - 5, DIREITA + 6)]
        assert valores == sorted(valores) and minimo <= valores[0] and valores[-1] == tudo


def test_o_lugar_do_numero_e_o_contrario_da_regua():
    for valor in (20, 250, 500, 990, 1000):
        assert valor_em(lugar_de(valor, 20, 1000), 20, 1000) == valor
    assert lugar_de(60, 60, 60) == ESQUERDA


# ---------- a mesa depois de uma jogada ----------

def test_pagar_tira_das_fichas_so_a_diferenca():
    c = agir(mesa(apostado=(10, 40, 0, 0)), Jogada(0, "pagar"))
    assert (c.fichas[0], c.apostado[0], c.investido[0], c.maior) == (870, 40, 130, 40)


def test_paga_o_blind_inteiro_mesmo_se_ele_saiu_curto():
    c = agir(mesa(apostado=(0, 5, 10, 0), maior=20), Jogada(0, "pagar"))
    assert c.apostado[0] == 20


def test_apostar_diz_ate_quanto_vai_e_muda_a_aposta_a_igualar():
    c = agir(mesa(apostado=(10, 40, 0, 0)), Jogada(0, "apostar", valor=100))
    assert (c.fichas[0], c.apostado[0], c.investido[0], c.maior) == (810, 100, 190, 100)


def test_quem_paga_com_menos_poe_tudo_o_que_tem():
    c = agir(mesa(fichas=(15, 860, 980, 900)), Jogada(0, "pagar"))
    assert (c.fichas[0], c.apostado[0], c.maior) == (0, 15, 40)


def test_correr_deixa_as_fichas_no_pote():
    c = agir(mesa(), Jogada(0, "correr"))
    assert c.ativos == (False, True, False, True) and c.investido == mesa().investido and c.fichas == mesa().fichas


def test_passar_nao_muda_nada():
    c = mesa(apostado=(0,) * 4, maior=0)
    assert agir(c, Jogada(0, "passar")) == c


def test_o_pote_do_meio_nao_conta_as_apostas_desta_rodada():
    assert mesa().pote == 320


# ---------- a mão acabou? ----------

@pytest.mark.parametrize("muda, terminou, resposta", [
    ({}, False, False),
    ({}, True, True),
    ({"ativos": (True, False, False, False)}, False, True),
    ({"fichas": (0, 0, 980, 0)}, False, True),                                             # todos puseram tudo
    ({"fichas": (0, 860, 980, 0)}, False, True),                                           # só o Bruno tem fichas, e já cobriu
    ({"fichas": (900, 0, 980, 0)}, False, False),                                          # só você tem fichas, e ainda deve 40
    ({"fichas": (900, 0, 980, 0), "apostado": (10, 5, 0, 0), "maior": 20}, False, False),  # o blind saiu curto: a dívida é 20
])
def test_quando_a_mao_acaba(muda, terminou, resposta):
    c = mesa(**muda)
    assert acabou(c, c, terminou) is resposta


def test_se_a_mesa_perdeu_cartas_a_mao_acabou():
    assert acabou(mesa(mesa=cs("10♠ 9♠ 3♠ 2♦ 2♥")), mesa(mesa=()), False)


# ---------- o que se vê ----------

@pytest.mark.parametrize("jogada, muda, texto", [
    (Jogada(0, "correr"), {}, "Corro"),
    (Jogada(0, "passar"), {}, "Passo"),
    (Jogada(0, "pagar"), {}, "Pago"),
    (Jogada(0, "pagar"), {"fichas": (40, 0, 0, 0)}, "Tudo!"),
    (Jogada(0, "apostar", valor=80), {}, "Aumento: 80"),
    (Jogada(0, "apostar", valor=80), {"maior": 0, "apostado": (0,) * 4}, "Aposto 80"),
    (Jogada(0, "apostar", valor=910), {"apostado": (10, 40, 0, 0)}, "Tudo!"),
    (Jogada(0, "apostar", valor=905), {"apostado": (10, 40, 0, 0)}, "Aumento: 905"),
])
def test_o_que_cada_um_diz(jogada, muda, texto):
    assert dizer(mesa(**muda), jogada) == texto


def tipos(lista):
    return [lance.tipo for lance in lista]


def test_no_meio_da_rodada_e_so_uma_fala():
    j = Jogada(0, "pagar")
    lista = lances(mesa(), j, agir(mesa(), j), None)
    assert tipos(lista) == ["falar"] and lista[0].depois == agir(mesa(), j)


def test_quando_a_rodada_fecha_as_apostas_vao_ao_pote_antes_da_carta():
    j = Jogada(0, "pagar")
    depois = mesa(mesa=cs("10♠ 9♠ 3♠ 2♦"), apostado=(0,) * 4)
    lista = lances(mesa(), j, depois, None)
    assert tipos(lista) == ["falar", "juntar", "abrir"]
    assert len(lista[1].depois.mesa) == 3 and lista[1].depois.pote == 400 and lista[1].depois.maior == 0 and lista[2].depois == depois


def test_sem_aposta_nao_ha_o_que_juntar():
    c = mesa(apostado=(0,) * 4, maior=0)
    assert tipos(lances(c, Jogada(0, "passar"), mesa(mesa=cs("10♠ 9♠ 3♠ 2♦")), None)) == ["falar", "abrir"]


CINCO = cs("10♠ 9♠ 3♠ 2♦ 2♥")


def test_com_todos_dentro_as_maos_abrem_antes_das_cartas_que_faltam():
    c = mesa(mesa=(), maior=40)
    fim = Fim(CINCO, {0: cs("8♥ 8♦"), 1: cs("A♠ A♥")}, (0, 400, 0, 0), "dois pares", cs("A♠ A♥ 2♦ 2♥ 10♠"))
    novas = mesa(fichas=(850, 1260, 970, 900), apostado=(10, 0, 10, 0), mesa=())
    lista = lances(c, Jogada(0, "pagar"), novas, fim)
    assert tipos(lista) == ["falar", "juntar", "mostrar", "abrir", "abrir", "abrir", "ganhar", "dar"]
    assert [len(x.depois.mesa) for x in lista[2:6]] == [0, 3, 4, 5]
    ganhar = lista[-2].depois
    assert ganhar.fichas == (860, 1260, 980, 900) and ganhar.pote == 0 and ganhar.cinco == fim.cinco
    assert ganhar.abertas == fim.maos and lista[-1].depois == novas


def test_se_todos_correram_ninguem_mostra_nada():
    c = mesa(ativos=(True, True, False, False))
    fim = Fim(c.mesa, {}, (0, 360, 0, 0))
    lista = lances(c, Jogada(0, "correr"), mesa(fichas=(900, 1220, 980, 900), apostado=(0,) * 4), fim)
    assert tipos(lista) == ["falar", "juntar", "ganhar", "dar"]
    assert all(not x.depois.abertas for x in lista) and lista[2].texto == "Bruno +360"


def test_uma_mao_que_passou_sem_ninguem_decidir_e_contada():
    c = mesa(ativos=(True, True, False, False))
    fim = Fim(c.mesa, {}, (0, 360, 0, 0))
    lista = lances(c, Jogada(0, "correr"), mesa(fichas=(880, 1240, 980, 900), apostado=(0,) * 4), fim)
    assert tipos(lista) == ["falar", "juntar", "ganhar", "relampago", "dar"]


def test_no_fim_da_partida_nao_vem_outra_mao():
    c = mesa(ativos=(True, True, False, False))
    assert tipos(lances(c, Jogada(0, "correr"), c, Fim(c.mesa, {}, (0, 360, 0, 0), segue=False)))[-1] == "ganhar"


def test_o_pote_dividido_diz_o_nome_de_quem_levou():
    assert dizer_ganhos(Fim((), {}, (150, 0, 0, 151), "flush")) == "Você +150 · Professor +151, com flush"


def test_a_cena_guarda_o_que_foi_investido_nas_rodadas_anteriores():
    v = ver(apostado=(0, 40, 0, 0))
    assert cena(v).investido == (0, 40, 0, 0) and cena(v, mesa()).investido == mesa().investido


def test_a_cena_acredita_no_motor_sobre_a_aposta_a_igualar():
    assert cena(ver(apostado=(0, 5, 10, 0), maior=20)).maior == 20


# ---------- a partida, com um motor de mentira ----------

def ver(mao="8♥ 8♦", na_mesa="10♠ 9♠ 3♠", fichas=(900, 860, 980, 900), apostado=(0, 40, 0, 0), ativos=(True, True, False, True),
        maior=40, pote=360, botao=3):
    return Visao(0, 0, cs(mao), {1: 2, 2: 2, 3: 2}, {"mesa": cs(na_mesa), "monte": (None,) * 41}, dict(enumerate(fichas)),
                 {"apostado": apostado, "ativos": ativos, "maior": maior, "pote": pote, "botao": botao})


class MotorDeMentira:
    """Fica parado numa visão, com estas jogadas legais."""
    def __init__(self, visao, legais, vez=0, terminou=False):
        self.v, self.legais, self._vez, self.fim, self.historico = visao, legais, vez, terminou, []
        self.mesa, self.maos = [], [[], [], [], []]

    def vez(self): return self._vez
    def visao(self, j): return self.v
    def jogadas_legais(self): return self.legais
    def jogar(self, j): self.historico.append(j)
    def situacao(self): return Situacao(self.fim, (1,) if self.fim else ())


def roteiro(visao=None, valores=(80, 120, 900), tipo="pagar", **resto):
    legais = [Jogada(0, "correr"), Jogada(0, tipo), *(Jogada(0, "apostar", valor=v) for v in valores)]
    r = RoteiroPoquer(lambda s: MotorDeMentira(visao or ver(), legais, **resto), 1)
    assert r.erro == ""
    r.apressar()
    return r


def textos(r):
    return [texto for texto, _ in r.falas()]


def test_os_botoes_dizem_o_preco():
    assert textos(roteiro()) == ["Pagar 40", "Aumentar para 80", "Correr"]


def test_o_preco_e_so_a_diferenca():
    r = roteiro(ver(apostado=(10, 40, 0, 0)), (80, 120, 910))
    assert textos(r) == ["Pagar 30", "Aumentar para 80", "Correr"]
    r.puxar(DIREITA)
    assert textos(r)[1] == "Apostar tudo: 910"


def test_quem_pode_passar_nao_ve_o_correr():
    r = roteiro(ver(apostado=(0,) * 4, maior=0), (20, 40, 900), "passar")
    assert textos(r) == ["Passar", "Apostar 20"]


def test_a_regua_muda_o_botao_e_a_jogada():
    r = roteiro()
    r.puxar((ESQUERDA + DIREITA) / 2)
    texto, jogada = r.falas()[1]
    assert texto == "Aumentar para 490" and jogada == Jogada(0, "apostar", valor=490)
    r.puxar(DIREITA)
    assert textos(r)[1] == "Apostar tudo: 900"


def test_pagar_com_o_que_sobrou():
    r = roteiro(ver(fichas=(15, 860, 980, 900)), ())
    assert textos(r) == ["Pagar com tudo: 15", "Correr"] and r.limites() is None
    r.puxar(DIREITA)
    assert r.valor == 0


def test_depois_de_jogar_a_regua_volta_ao_minimo():
    r = roteiro()
    r.puxar(DIREITA)
    r.jogar(Jogada(0, "pagar"))
    r.apressar()
    assert r.valor == 0 and textos(r)[1] == "Aumentar para 80"


def test_a_aposta_tambem_espera_o_respiro():
    r = roteiro()
    r.passar_o_tempo(10.0)
    r.falar(r.falas()[0][1])
    assert r.motor.historico == []
    r.passar_o_tempo(10.0 + RESPIRO + 0.01)
    r.falar(r.falas()[0][1])
    assert r.motor.historico == [Jogada(0, "pagar")]


def test_sem_fichas_a_partida_acaba_para_voce_e_nao_ha_botao():
    fora = ver(fichas=(0, 1360, 980, 1300), ativos=(False, True, True, True))
    r = roteiro(fora, vez=2)                # o motor espera a Carla
    assert r.frase() == "Acabaram as fichas" and r.falas() == [] and r.limites() is None
    assert r.vitorias["partidas"] == 1 and r.vitorias["você"] == 0


def test_quem_correu_sem_estar_a_zero_continua_na_partida():
    assert roteiro(ver(ativos=(False, True, True, True))).frase() == "Sua vez"
    assert roteiro(ver(fichas=(0, 1360, 980, 1300))).frase() == "Sua vez"       # tudo na mesa, e ainda na mão


# ---------- quem está do outro lado ----------

def com_a_aula(funcao, **partes):
    """Chama a função com um baralho.poquer de mentira no lugar do seu."""
    modulo = SimpleNamespace(**partes)
    antes = {n: sys.modules.get(n) for n in ("baralho", "baralho.poquer")}
    sys.modules["baralho"], sys.modules["baralho.poquer"] = SimpleNamespace(poquer=modulo), modulo
    try:
        return funcao()
    finally:
        for nome, m in antes.items():
            sys.modules.pop(nome) if m is None else sys.modules.__setitem__(nome, m)


def escolha(chance, sorte=0.99, legais=("correr", "pagar", "apostar 80", "apostar 120", "apostar 900"), **muda):
    v = ver(**muda)
    a = Apostador(SimpleNamespace(random=lambda: sorte))

    def chance_de_vencer(mao, mesa, rivais, rng, n):
        assert rivais == sum(v.extras["ativos"]) - 1        # ele não conta a si mesmo
        return chance
    return com_a_aula(lambda: str(a.escolher(v, [Jogada.de_texto(t, 0) for t in legais])), chance_de_vencer=chance_de_vencer)


def test_paga_quando_a_chance_cobre_o_preco():
    assert escolha(0.09) == "correr" and escolha(0.11) == "pagar"          # 40 para disputar 400: um décimo


def test_o_que_ja_foi_posto_nao_entra_no_preco():
    assert escolha(0.08, apostado=(10, 40, 0, 0)) == "pagar"               # 30 para disputar 390


def test_quem_tem_menos_fichas_paga_menos():
    assert escolha(0.05, fichas=(15, 860, 980, 900)) == "pagar"            # 15 para disputar 375


def test_de_graca_ninguem_corre():
    assert escolha(0.0, legais=("correr", "passar", "apostar 20"), apostado=(0,) * 4, maior=0) == "passar"


def test_aumenta_com_mao_boa_e_poe_tudo_com_mao_otima():
    assert escolha(0.6, 0.4) == "apostar 80" and escolha(0.95, 0.4) == "apostar 900"
    assert escolha(0.6, 0.6) == "pagar" and escolha(0.4, 0.4) == "pagar"


def test_de_vez_em_quando_blefa():
    assert escolha(0.2, 0.03) == "apostar 80" and escolha(0.2, 0.05) == "pagar"


def test_sem_poder_apostar_paga():
    assert escolha(0.95, 0.0, legais=("correr", "pagar")) == "pagar"


def test_os_tempos_cobrem_todos_os_lances():
    assert set(aposta.TEMPOS) == {"falar", "juntar", "abrir", "mostrar", "ganhar", "relampago", "dar"}


class MotorQueAcaba(MotorDeMentira):
    """Você paga, e a mão acaba com cartas por abrir. A lista da mesa pode ser outra."""
    def jogar(self, j):
        super().jogar(j)
        self.v = ver("2♣ 3♣", "", (1290, 0, 970, 880), (0, 0, 10, 20), (True, False, True, True), 20, 30, 1)


def test_se_o_motor_trocou_a_lista_da_mesa_o_pote_ainda_aparece():
    v = ver(fichas=(900, 0, 980, 900), apostado=(0, 390, 0, 0), ativos=(True, True, False, False), pote=390, maior=390)
    r = RoteiroPoquer(lambda s: MotorQueAcaba(v, [Jogada(0, "correr"), Jogada(0, "pagar")]), 1)
    r.apressar()
    r.jogar(Jogada(0, "pagar"))
    assert r.erro == "" and [x.tipo for x in r.rodada] == ["falar", "juntar", "ganhar", "dar"]
    assert r.rodada[2].ganhos == (780, 0, 0, 0) and r.ultima == "Você +780"


# ---------- quem leva, com as funções do estudante ----------

def pagar(c, notas, camadas=None, depois=None, na_mesa=CINCO):
    """O fim da mão com notas de mentira: notas[j] é a de quem tem a cadeira j."""
    maos = [(j,) for j in range(4)]
    r = roteiro()
    return com_a_aula(lambda: r._fim_da_mao(c, na_mesa, maos, depois or mesa()), CATEGORIAS=("carta alta", "par"),
                      melhor_mao=lambda cartas: ((notas[cartas[0]],), cartas),
                      potes=lambda investido, ativos: camadas or [(sum(investido), ativos)],
                      dividir_pote=lambda pote, n: [pote // n + (i < pote % n) for i in range(n)])


def test_a_melhor_nota_leva_e_mostra_as_cinco():
    fim = pagar(mesa(), {0: 0, 1: 1, 3: 0})
    assert fim.ganhos == (0, 360, 0, 0) and fim.nome == "par" and fim.cinco[0] == 1
    assert set(fim.maos) == {0, 1, 3} and fim.mesa == CINCO


def test_no_empate_a_ficha_que_sobra_vai_para_o_primeiro_depois_do_botao():
    c = mesa(investido=(100, 141, 20, 100), ativos=(True, True, False, False), botao=0)
    assert pagar(c, {0: 1, 1: 1}).ganhos == (180, 181, 0, 0)


def test_quem_leva_duas_camadas_soma_as_duas():
    c = mesa(ativos=(True, True, False, True))
    assert pagar(c, {0: 0, 1: 1, 3: 0}, [(300, [0, 1, 3]), (60, [1, 3])]).ganhos == (0, 360, 0, 0)
    assert pagar(c, {0: 1, 1: 0, 3: 0}, [(300, [0, 1, 3]), (61, [1, 3])]).ganhos == (300, 31, 0, 30)


def test_a_camada_de_uma_pessoa_so_volta_para_ela():
    c = mesa(ativos=(True, True, False, False))
    assert pagar(c, {0: 1, 1: 0}, [(300, [0, 1]), (40, [1]), (20, [2])]).ganhos == (300, 40, 20, 0)


class MotorQueLimpa(MotorDeMentira):
    """Ao acabar a mão, esvazia as mesmas listas em vez de criar outras."""
    def __init__(self, visao, legais):
        super().__init__(visao, legais)
        self.mesa, self.maos = list(CINCO), [[0], [1], [2], [3]]

    def jogar(self, j):
        super().jogar(j)
        self.v = ver("2♣ 3♣", "", (890, 1230, 980, 900), (0, 0, 0, 0), maior=0, pote=0)
        for mao in self.maos:
            mao.clear()


def test_as_maos_sao_guardadas_antes_da_jogada():
    v = ver(na_mesa="10♠ 9♠ 3♠ 2♦ 2♥", ativos=(True, True, False, False))
    r = RoteiroPoquer(lambda s: MotorQueLimpa(v, [Jogada(0, "pagar")]), 1)
    r.apressar()
    com_a_aula(lambda: r.jogar(Jogada(0, "pagar")), CATEGORIAS=("par",), melhor_mao=lambda cartas: ((0,), cartas),
               potes=lambda investido, ativos: [(sum(investido), ativos)], dividir_pote=lambda pote, n: [pote // n] * n)
    assert r.erro == "" and r.rodada[2].depois.abertas == {0: (0,), 1: (1,)}


def test_a_lista_trocada_tambem_devolve_os_blinds_da_mao_nova():
    c = mesa(fichas=(860, 860, 980, 900), apostado=(40, 40, 0, 0))
    depois = mesa(fichas=(860, 1240, 960, 900), apostado=(0, 10, 20, 0))
    assert pagar(c, {}, depois=depois, na_mesa=cs("10♠ 9♠ 3♠")).ganhos == (0, 390, 0, 0)


@pytest.mark.parametrize("quantas, nome", [(3, "Flop"), (4, "Turn"), (5, "River")])
def test_cada_carta_da_mesa_tem_nome(quantas, nome):
    assert roteiro()._narrar(aposta.Lance("abrir", None, mesa(mesa=CINCO[:quantas]))) == nome
