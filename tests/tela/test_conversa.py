"""A mesa do Truco (gui/conversa.py), com um motor de mentira: sem janela e sem Pygame."""
import sys
from pathlib import Path
from types import SimpleNamespace

from apoio import c
from contrato import Jogada, Situacao, Visao

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "gui"))
from arrasto import LARGA  # noqa: E402
from conversa import (COSTAS, FEITAS, MINI, MONTE, RESPIRO, RoteiroTruco, cena, dizer_pontos, lances, parada,  # noqa: E402
                      trajeto)
from rodada import LEQUE, MAO_Y, VAZA  # noqa: E402


def cs(texto):
    return tuple(c(t) for t in texto.split())


def visao(mao, mesa="", de=(), na_vaza=None, vez=0, valor=1, pedido=0, resultados=(), placar=(0, 0),
          outros=(3, 3, 3), monte=28, vira="", onze=False, ferro=False):
    postas = cs(mesa)
    return Visao(0, vez, cs(mao), dict(zip((1, 2, 3), outros)),
                 {"mesa": postas, "monte": (None,) * monte, "vira": cs(vira)}, dict(enumerate(placar)),
                 {"jogou": tuple(de), "na_vaza": len(postas) if na_vaza is None else na_vaza, "valor": valor,
                  "pedido": pedido, "resultados": tuple(resultados), "mao_de_onze": onze, "mao_de_ferro": ferro})


def joga(quem, texto):
    """"5♥" é uma carta; "trucar", "aceitar" e "correr" são falas."""
    return Jogada(quem, texto) if texto.isalpha() else Jogada(quem, "jogar", cs(texto))


class MotorDeMentira:
    """Cada linha da história é (a jogada, a visão depois dela, as outras jogadas legais)."""
    regras = SimpleNamespace(escada=(3, 6, 9, 12), valor_mao_de=3)

    def __init__(self, historia, vencedores=None):
        self.historia, self.i, self.vencedores = historia, 0, vencedores

    def vez(self):
        return self.historia[self.i][1].vez

    def visao(self, jogador):
        return self.historia[self.i][1]

    def jogadas_legais(self):
        if self.i == len(self.historia) - 1:
            return []
        proxima = self.historia[self.i + 1]
        return [proxima[0], *(joga(0, t) for t in proxima[2:])]

    def jogar(self, jogada):
        assert jogada == self.historia[self.i + 1][0]
        self.i += 1

    def situacao(self):
        fim = self.vencedores is not None and self.i == len(self.historia) - 1
        return Situacao(fim, self.vencedores if fim else ())


class RoteiroDeMentira(RoteiroTruco):
    leva = 1

    def tipo_de_colega(self, rng):
        return SimpleNamespace(escolher=lambda visao, jogadas: jogadas[0])

    def quem_leva(self, vaza, vira):
        assert len(vaza) == 4
        return self.leva


def mesa(*historia, vencedores=None):
    r = RoteiroDeMentira(lambda semente: MotorDeMentira(historia, vencedores), 1)
    r.passar_o_tempo(0.0)
    assert not r.erro, r.erro
    return r


def andar(r, agora=0.0):
    """Passa quadros até a mesa parar. Devolve as frases vistas e a hora."""
    vistas = []
    for _ in range(10_000):
        r.passar_o_tempo(agora)
        assert not r.erro, r.erro
        if not r.ocupada:
            return vistas, agora
        if not vistas or vistas[-1] != r.frase():
            vistas.append(r.frase())
        agora += 1 / 60
    raise AssertionError("a fila não acaba")


def tipos(lista):
    return [lance.tipo for lance in lista]


# ---------- a cena ----------

def test_a_cena_separa_as_vazas_que_acabaram():
    v = visao("5♥", "3♥ 4♣ A♥ K♦ 2♥ 3♣ 4♥ 5♦ 6♣", (0, 1, 2, 3, 1, 2, 3, 0, 1), na_vaza=1, resultados=(1, None))
    ce = cena(v)
    assert ce.feitas == ((cs("3♥ 4♣ A♥ K♦"), 1), (cs("2♥ 3♣ 4♥ 5♦"), None))
    assert ce.vaza == ((1, c("6♣")),) and ce.outros == (0, 3, 3, 3)
    entre = cena(visao("5♥ 6♥", "3♥ 4♣ A♥ K♦", (0, 1, 2, 3), na_vaza=0, resultados=(1,)))
    assert entre.vaza == () and len(entre.feitas) == 1


def test_a_cena_traz_a_conversa_e_o_placar():
    ce = cena(visao("5♥", valor=3, pedido=6, placar=(4, 7), vira="6♥", onze=True, ferro=True))
    assert (ce.valor, ce.pedido, ce.placar, ce.vira, ce.onze, ce.ferro) == (3, 6, (4, 7), cs("6♥"), True, True)
    assert ce.monte == 28 and ce.fala == ()


# ---------- os lances ----------

def test_uma_carta_e_um_lance():
    antes, depois = cena(visao("5♥ 6♥ 7♥")), cena(visao("5♥ 7♥", "6♥", (0,), vez=1))
    lista = lances(antes, joga(0, "6♥"), depois, None)
    assert tipos(lista) == ["jogar"] and lista[0].depois == depois and lista[0].carta == c("6♥")


def test_a_quarta_carta_fecha_a_vaza():
    antes = cena(visao("6♥ 7♥", "5♥ K♦ A♥", (0, 1, 2), vez=3, outros=(2, 2, 3)))
    depois = cena(visao("6♥ 7♥", "5♥ K♦ A♥ 3♦", (0, 1, 2, 3), 0, vez=3, resultados=(1,), outros=(2, 2, 2)))
    lista = lances(antes, joga(3, "3♦"), depois, lambda vaza, vira: 3)
    assert tipos(lista) == ["jogar", "recolher"]
    assert len(lista[0].depois.vaza) == 4 and not lista[0].depois.feitas and lista[0].depois.outros == (0, 2, 2, 2)
    assert lista[1].quem == 3 and lista[1].depois == depois


def ultima(placar, quem=3):
    """A quarta carta da segunda vaza acaba a mão: a visão que chega já é da mão seguinte."""
    antes = cena(visao("7♥", "5♥ K♦ A♥ 3♦ 2♣ 4♦ 6♥", (0, 1, 2, 3, 3, 0, 1), 3, vez=2, resultados=(1,), outros=(1, 2, 1)))
    depois = cena(visao("Q♥ J♥ 4♥", vez=1, placar=placar))
    return lances(antes, joga(2, "5♠"), depois, lambda vaza, vira: quem)


def test_a_ultima_vaza_da_mao_aparece_inteira():
    lista = ultima((0, 1))
    assert tipos(lista) == ["jogar", "recolher", "pontos", "dar"]
    assert lista[1].depois.vaza == () and lista[1].depois.feitas[1] == (cs("2♣ 4♦ 6♥ 5♠"), 1) and lista[1].depois.mao == cs("7♥")
    assert lista[1].depois.placar == (0, 0) and lista[2].depois.placar == (0, 1) and lista[2].pontos == (0, 1)
    assert lista[2].depois.mao == cs("7♥") and lista[3].depois.mao == cs("Q♥ J♥ 4♥")


def test_a_vaza_que_cangou_nao_e_de_ninguem():
    lista = ultima((0, 1), quem=None)
    assert lista[1].quem is None and lista[1].depois.feitas[1][1] is None


def test_mao_em_que_ninguem_pontua_tambem_acaba():
    assert tipos(ultima((0, 0))) == ["jogar", "recolher", "pontos", "dar"]


def test_a_ultima_mao_da_partida_nao_da_cartas():
    antes = cena(visao("", "5♥ K♦ A♥ 3♦ 2♣ 4♦ 6♥", (0, 1, 2, 3, 3, 0, 1), 3, vez=2, resultados=(1,), placar=(3, 11)))
    depois = cena(visao("", "5♥ K♦ A♥ 3♦ 2♣ 4♦ 6♥ 5♠", (0, 1, 2, 3, 3, 0, 1, 2), 0, vez=3, resultados=(1, 1), placar=(3, 12)))
    lista = lances(antes, joga(2, "5♠"), depois, lambda vaza, vira: 3)
    assert tipos(lista) == ["jogar", "recolher", "pontos"] and lista[-1].depois == depois


def test_o_grito_nao_mexe_em_carta_e_fica_no_ar():
    antes, depois = cena(visao("5♥ 6♥ 7♥")), cena(visao("5♥ 6♥ 7♥", vez=1, pedido=3))
    lista = lances(antes, joga(0, "trucar"), depois, None)
    assert tipos(lista) == ["falar"] and lista[0].texto == "Truco!"
    assert lista[0].depois.fala == (0, "Truco!") and lista[0].depois == depois


def test_cada_grito_tem_o_seu_nome():
    antes = cena(visao("5♥"))
    ditos = [lances(antes, joga(1, "trucar"), cena(visao("5♥", pedido=p)), None)[0].texto for p in (3, 6, 9, 12, 8)]
    assert ditos == ["Truco!", "Seis!", "Nove!", "Doze!", "8!"]


def test_aceitar_cala_o_grito():
    antes, depois = cena(visao("5♥", vez=1, pedido=3)), cena(visao("5♥", valor=3))
    lance, = lances(antes, joga(1, "aceitar"), depois, None)
    assert (lance.texto, lance.depois.fala, lance.depois.valor) == ("Aceito", (), 3)


def test_na_mao_de_11_aceitar_e_jogar():
    lance, = lances(cena(visao("5♥", onze=True)), joga(0, "aceitar"), cena(visao("5♥", valor=3)), None)
    assert lance.texto == "Jogamos"


def test_quem_corre_encerra_a_mao():
    antes = cena(visao("5♥ 7♥", "6♥", (0,), vez=1, valor=3, pedido=6, placar=(2, 2)))
    lista = lances(antes, joga(1, "correr"), cena(visao("Q♥ J♥ 4♥", vez=1, placar=(5, 2))), None)
    assert tipos(lista) == ["falar", "pontos", "dar"] and lista[0].texto == "Corro"
    assert lista[0].depois.mao == cs("5♥ 7♥") and lista[0].depois.pedido == 0 and lista[0].depois.vaza
    assert lista[1].pontos == (3, 0) and lista[2].depois.mao == cs("Q♥ J♥ 4♥")


def test_correr_na_ultima_mao_nao_da_cartas():
    antes = cena(visao("5♥ 6♥ 7♥", vez=1, pedido=3, placar=(11, 2)))
    lista = lances(antes, joga(1, "correr"), cena(visao("5♥ 6♥ 7♥", vez=1, placar=(12, 2))), None)
    assert tipos(lista) == ["falar", "pontos"]


# ---------- o que está no ar ----------

def test_a_carta_que_voa_nao_esta_em_dois_lugares():
    antes = cena(visao("6♥ 7♥", "5♥ K♦ A♥", (0, 1, 2), vez=3, outros=(2, 2, 3)))
    depois = cena(visao("6♥ 7♥", "5♥ K♦ A♥ 3♦", (0, 1, 2, 3), 0, vez=3, resultados=(1,), outros=(2, 2, 2)))
    cai, recolhe = lances(antes, joga(3, "3♦"), depois, lambda vaza, vira: 3)
    assert parada(antes, cai).outros[3] == 2
    assert trajeto(antes, cai) == [(c("3♦"), LEQUE[3], VAZA[3], COSTAS, LARGA)]
    assert parada(cai.depois, recolhe).vaza == ()
    voo = trajeto(cai.depois, recolhe)
    assert [v[1] for v in voo] == [VAZA[i] for i in range(4)] and voo[0][2] == FEITAS[0] and voo[0][3:] == (LARGA, MINI)
    assert len({v[2] for v in voo}) == 4


def test_a_sua_carta_sai_da_mao_e_a_segunda_vaza_vai_para_a_segunda_linha():
    ce = cena(visao("5♥ 6♥", "3♥ 4♣ A♥ K♦ 2♥ 3♣ 4♥", (0, 1, 2, 3, 1, 2, 3), 3, resultados=(1,)))
    cai, recolhe, *_ = lances(ce, joga(0, "6♥"), cena(visao("5♥", placar=(0, 1))), lambda vaza, vira: 0)
    assert parada(ce, cai).mao == cs("5♥")
    (_, (_, y), ate, sai, _), = trajeto(ce, cai)
    assert (y, ate, sai) == (MAO_Y, VAZA[0], LARGA)
    assert trajeto(cai.depois, recolhe)[0][2] == FEITAS[1]


def test_as_cartas_novas_saem_do_monte():
    dar = ultima((0, 1))[-1]
    vazia = parada(dar.depois, dar)
    assert vazia.mao == () and sum(vazia.outros) == 0 and vazia.monte == 28
    voo = trajeto(dar.depois, dar)
    assert len(voo) == 6 and all(v[1] == MONTE for v in voo) and [v[0] for v in voo[:3]] == [None] * 3


def test_a_fala_nao_mexe_na_mesa():
    ce = cena(visao("5♥ 6♥ 7♥"))
    lance, = lances(ce, joga(0, "trucar"), cena(visao("5♥ 6♥ 7♥", vez=1, pedido=3)), None)
    assert parada(ce, lance) == ce and trajeto(ce, lance) == []


# ---------- a conversa ----------

def gritam(**k):
    """Você joga, e o professor pede truco antes de jogar a dele. Depois vem a sua resposta."""
    return mesa((None, visao("5♥ 6♥ 7♥")), (joga(0, "5♥"), visao("6♥ 7♥", "5♥", (0,), vez=3), "trucar"),
                (joga(3, "trucar"), visao("6♥ 7♥", "5♥", (0,), pedido=3)),
                (joga(0, "aceitar"), visao("6♥ 7♥", "5♥", (0,), valor=3), "correr", "trucar"), **k)


def test_o_grito_do_outro_fica_na_tela_ate_a_resposta():
    r = gritam()
    r.jogar(joga(0, "5♥"))
    vistas, _ = andar(r)
    assert vistas == ["Você joga", "Professor: Truco!"]
    assert r.cena.fala == (3, "Truco!") and r.frase() == "E agora?"
    r.jogar(joga(0, "aceitar"))
    r.passar_o_tempo(50.0)
    assert r.frase() == "Você: Aceito" and r.cena.fala == (3, "Truco!")
    r.apressar()
    assert r.cena.fala == () and r.cena.valor == 3


def test_o_grito_aparece_tambem_para_quem_apressou():
    r = gritam()
    r.jogar(joga(0, "5♥"))
    r.apressar()
    assert r.cena.fala == (3, "Truco!") and r.cena.pedido == 3


def test_os_botoes_dizem_o_preco():
    r = gritam()
    assert [t for t, _ in r.falas()] == ["Truco!"]
    r.jogar(joga(0, "5♥"))
    assert r.falas() == []                      # com a mesa em movimento, ninguém responde
    r.apressar()
    assert [t for t, _ in r.falas()] == ["Aceitar: vale 3", "Correr: eles +1", "Seis!"]


def test_o_proximo_grito_conta_do_pedido_ou_do_valor():
    for valor, pedido, esperado in ((1, 0, "Truco!"), (3, 0, "Seis!"), (1, 3, "Seis!"), (6, 9, "Doze!")):
        r = mesa((None, visao("5♥", valor=valor, pedido=pedido)))
        assert r.proximo_grito() == esperado


def test_mao_de_11():
    r = mesa((None, visao("5♥ 6♥ 7♥", placar=(11, 4), onze=True)),
             (joga(0, "aceitar"), visao("5♥ 6♥ 7♥", placar=(11, 4), valor=3), "correr"))
    assert [t for t, _ in r.falas()] == ["Jogar: vale 3", "Correr: eles +1"] and r.frase() == "Mão de 11: jogar?"


def test_na_mao_de_11_dos_outros_e_so_a_sua_vez():
    r = mesa((None, visao("5♥ 6♥ 7♥", placar=(4, 11), onze=True)), (joga(0, "5♥"), visao("6♥ 7♥")))
    assert r.falas() == [] and r.frase() == "Sua vez"


def test_o_clique_que_ja_vinha_nao_responde():
    """Dois cliques seguidos: o primeiro apressa, e o segundo cai num botão que acabou de aparecer."""
    r = gritam()
    r.jogar(joga(0, "5♥"))
    r.passar_o_tempo(10.0)
    r.apressar()
    aceitar = r.falas()[0][1]
    r.falar(aceitar)                            # antes mesmo de um quadro
    r.passar_o_tempo(10.1)
    r.falar(aceitar)
    r.passar_o_tempo(10.1 + RESPIRO - 0.05)
    r.falar(aceitar)
    assert r.motor.i == 2 and not r.pronta
    r.passar_o_tempo(10.1 + RESPIRO + 0.01)
    assert r.pronta
    r.falar(aceitar)
    assert r.motor.i == 3 and not r.pronta


def test_apressar_antes_de_um_quadro_nao_pula_o_respiro():
    r = gritam()
    r.passar_o_tempo(5.0)
    r.jogar(joga(0, "5♥"))
    r.apressar()
    r.falar(r.falas()[0][1])
    assert r.motor.i == 2


def test_o_respiro_conta_de_novo_a_cada_parada():
    r = gritam()
    r.passar_o_tempo(5.0)
    assert r.pronta
    r.jogar(joga(0, "5♥"))
    _, hora = andar(r, 5.0)
    assert not r.pronta
    r.passar_o_tempo(hora + RESPIRO + 0.01)
    assert r.pronta


def test_partida_nova_no_mesmo_instante_tambem_respira():
    r = gritam()
    r.passar_o_tempo(5.0)
    r.nova(2)
    assert not r.pronta
    r.passar_o_tempo(5.1)
    assert not r.pronta


# ---------- o tempo e as palavras ----------

def test_a_vaza_fica_a_vista_antes_de_sair():
    r = mesa((None, visao("5♥", "3♥ 4♣ A♥", (1, 2, 3), outros=(0, 0, 0))),
             (joga(0, "5♥"), visao("Q♥ J♥ 4♥", placar=(0, 1))))
    r.jogar(joga(0, "5♥"))
    r.passar_o_tempo(1.0)
    r.passar_o_tempo(1.0 + r.duracao)
    assert r.passo.tipo == "recolher" and r.frase() == "Bruno leva a vaza"
    inicio = 1.0 + r.tempos["jogar"]
    assert r.andamento(inicio + 0.49 * r.duracao) == 0 and 0 < r.andamento(inicio + 0.75 * r.duracao) < 1
    assert r.andamento(inicio + r.duracao) == 1


def test_a_mao_contada_do_comeco_ao_fim():
    r = mesa((None, visao("5♥", "3♥ 4♣ A♥", (1, 2, 3), outros=(0, 0, 0))),
             (joga(0, "5♥"), visao("Q♥ J♥ 4♥", placar=(0, 1))))
    assert r.pontos == ()
    r.jogar(joga(0, "5♥"))
    assert andar(r)[0] == ["Você joga", "Bruno leva a vaza", "Fim da mão: eles +1", "Cartas novas"]
    assert r.pontos == (0, 1) and r.cena.mao == cs("Q♥ J♥ 4♥")
    r.rever()
    assert r.cena.mao == cs("5♥") and len(andar(r)[0]) == 4


def test_cangou():
    RoteiroDeMentira.leva = None
    try:
        r = mesa((None, visao("5♥", "3♥ 4♣ A♥", (1, 2, 3), outros=(0, 0, 0))), (joga(0, "5♥"), visao("Q♥ J♥ 4♥")))
        r.jogar(joga(0, "5♥"))
        assert andar(r)[0][1:3] == ["Cangou", "Fim da mão: ninguém pontua"]
    finally:
        RoteiroDeMentira.leva = 1


def test_dizer_pontos():
    assert [dizer_pontos(p) for p in ((3, 0), (0, 12), (0, 0))] == ["nós +3", "eles +12", "ninguém pontua"]


def test_quem_venceu():
    for vencedores, frase, quem in (((0, 2), "Vocês venceram", "nós"), ((1, 3), "Eles venceram", "eles")):
        r = mesa((None, visao("5♥")), (joga(0, "5♥"), visao("", "5♥", (0,))), vencedores=vencedores)
        r.jogar(joga(0, "5♥"))
        andar(r)
        assert r.frase() == frase and r.vitorias == {"partidas": 1, quem: 1}
