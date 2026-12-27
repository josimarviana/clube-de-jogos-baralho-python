"""A mesa da Escopa (gui/captura.py), com um motor de mentira: sem janela e sem Pygame."""
import random
import sys
from pathlib import Path

from apoio import c
from contrato import Jogada, Situacao, Visao

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "gui"))
from arrasto import ALTA, LARGA, achar  # noqa: E402
from captura import (CABEM, LEQUE, MONTE, PILHA, Colega, RoteiroEscopa, arrumar_mesa, cena, lances,  # noqa: E402
                     parada, trajeto)
from rodada import LARGURA_DA_MAO, MAO_Y, MARGEM, arrumar_mao  # noqa: E402


def cs(texto):
    return tuple(c(t) for t in texto.split())


def visao(mao, dela, mesa, monte=10, levou=(0, 0), escopas=(0, 0), placar=(0, 0), rodada=0, vez=0):
    return Visao(0, vez, cs(mao), {1: dela},
                 {"mesa": cs(mesa), "monte": (None,) * monte, **{f"capturadas-{j}": (c("A♣"),) * n for j, n in enumerate(levou)}},
                 dict(enumerate(placar)), {"escopas": escopas, "rodada": rodada})


def joga(quem, texto):
    return Jogada(quem, "jogar", cs(texto))


class MotorDeMentira:
    """Cada linha da história é (a jogada, a visão depois dela). As legais da sua vez vêm à parte."""

    def __init__(self, historia, legais=(), vencedores=None):
        self.historia, self.legais, self.i, self.vencedores = historia, legais, 0, vencedores

    def vez(self):
        return self.historia[self.i][1].vez

    def visao(self, jogador):
        return self.historia[self.i][1]

    def jogadas_legais(self):
        return list(self.legais) if self.vez() == 0 else [self.historia[self.i + 1][0]]

    def jogar(self, jogada):
        assert jogada == self.historia[self.i + 1][0], jogada
        self.i += 1

    def situacao(self):
        fim = self.vencedores is not None and self.i == len(self.historia) - 1
        return Situacao(fim, self.vencedores if fim else ())


# a mesa da aula 21: a Q♠ leva o 7♦, ou o 4♣ com o 3♠; o 2♥ só pode ser deixado
LEGAIS = [joga(0, t) for t in ("Q♠", "Q♠ 7♦", "Q♠ 4♣ 3♠", "2♥", "K♣", "K♣ 4♣ A♥")]
ANTES = visao("Q♠ 2♥ K♣", 3, "7♦ 4♣ 3♠ A♥")


def partida(depois=None, texto="Q♠ 7♦", legais=LEGAIS, antes=ANTES, vencedores=None):
    depois = depois or visao("2♥ K♣", 3, "4♣ 3♠ A♥", levou=(2, 0))
    return RoteiroEscopa(lambda semente: MotorDeMentira([(None, antes), (joga(0, texto), depois)], legais, vencedores), 1)


def ate_parar(r, agora=0.0):
    vistas = []
    for _ in range(10_000):
        r.passar_o_tempo(agora)
        if not r.ocupada:
            return vistas
        if not vistas or vistas[-1] != r.frase():
            vistas.append(r.frase())
        agora += 1 / 60
    raise AssertionError("a fila não acaba")


# ---------- a jogada pela metade ----------

def test_sem_escolha_a_mesa_nao_da_dica():
    r = partida()
    assert r.cabem() == set() and r.possiveis() == LEGAIS and r.escolhidas == ()


def test_a_escolha_estreita_as_jogadas():
    r = partida()
    r.escolher(c("Q♠"))
    assert r.escolhidas == cs("Q♠") and r.cabem() == set(cs("7♦ 4♣ 3♠"))
    r.escolher(c("4♣"))
    assert r.cabem() == set(cs("3♠")) and r.pronta() is None and r.motor.i == 0


def test_a_captura_acontece_quando_nada_mais_falta():
    r = partida()
    r.escolher(c("Q♠"))
    r.escolher(c("7♦"))
    assert r.motor.i == 1 and r.escolhidas == () and r.ocupada


def test_tanto_faz_comecar_pela_mesa():
    r = partida()
    r.escolher(c("4♣"))
    assert r.cabem() == set(cs("Q♠ 3♠ K♣ A♥"))
    r = partida()
    r.escolher(c("7♦"))
    r.escolher(c("Q♠"))
    assert r.motor.i == 1


def test_um_clique_so_nunca_joga():
    r = partida(visao("Q♠ K♣", 3, "7♦ 4♣ 3♠ A♥ 2♥"), "2♥")
    r.escolher(c("2♥"))
    assert r.motor.i == 0 and r.pronta() == joga(0, "2♥") and r.cabem() == set()
    r.escolher(c("2♥"))
    assert r.motor.i == 1


def test_deixar_na_mesa_a_carta_que_podia_levar():
    r = partida(visao("2♥ K♣", 3, "7♦ 4♣ 3♠ A♥ Q♠"), "Q♠")
    r.escolher(c("Q♠"))
    r.escolher(c("Q♠"))
    assert r.motor.i == 1


def test_clicar_de_novo_tira_da_escolha():
    r = partida()
    for t in ("Q♠", "4♣", "4♣"):
        r.escolher(c(t))
    assert r.escolhidas == cs("Q♠") and r.motor.i == 0
    r.escolher(c("4♣"))
    r.escolher(c("Q♠"))
    assert r.escolhidas == cs("4♣")
    r.escolher(c("4♣"))
    assert r.escolhidas == () and r.motor.i == 0        # uma carta da mesa, sozinha, não é jogada


def test_carta_que_nao_combina_comeca_outra_escolha():
    r = partida()
    r.escolher(c("Q♠"))
    r.escolher(c("K♣"))
    assert r.escolhidas == cs("K♣")
    r.escolher(c("7♦"))                                 # o rei não leva o sete
    assert r.escolhidas == cs("7♦")


def test_carta_que_ninguem_leva_nao_fica_escolhida():
    r = partida(legais=[joga(0, "2♥")])
    r.escolher(c("7♦"))
    assert r.escolhidas == ()


def test_se_ainda_cabe_outra_a_mesa_espera():
    """Num jogo em que uma captura pode crescer, quem diz que acabou é a pessoa."""
    r = partida(legais=[joga(0, "Q♠ 7♦"), joga(0, "Q♠ 7♦ 4♣")])
    r.escolher(c("Q♠"))
    r.escolher(c("7♦"))
    assert r.motor.i == 0 and r.pronta() == joga(0, "Q♠ 7♦") and r.cabem() == {c("4♣")}


def test_com_a_mesa_em_movimento_nao_se_escolhe():
    r = partida()
    r.jogar(joga(0, "Q♠ 7♦"))
    r.escolher(c("K♣"))
    assert r.escolhidas == () and r.motor.i == 1
    r.apressar()
    r.escolher(c("K♣"))
    assert r.escolhidas == cs("K♣")
    r.nova(2)
    assert r.escolhidas == ()


# ---------- os lances ----------

def test_a_carta_cai_na_mesa_antes_de_levar():
    depois = visao("2♥ K♣", 3, "4♣ 3♠ A♥", levou=(2, 0))
    cai, leva = lances(cena(ANTES), joga(0, "Q♠ 7♦"), cena(depois))
    assert cai.tipo == "jogar" and cai.depois.mesa == cs("7♦ 4♣ 3♠ A♥ Q♠") and cai.depois.mao == cs("2♥ K♣")
    assert (leva.tipo, leva.quem, leva.cartas, leva.escopa) == ("levar", 0, cs("Q♠ 7♦"), False)
    assert leva.depois == cena(depois)


def test_deixar_e_um_lance_so():
    antes, depois = visao("Q♠", 3, "7♦", vez=1), visao("Q♠", 2, "7♦ 2♣")
    [cai] = lances(cena(antes), joga(1, "2♣"), cena(depois))
    assert (cai.quem, cai.depois) == (1, cena(depois))


def test_escopa_e_quando_o_motor_diz():
    antes = visao("Q♠ 2♥", 3, "7♦")
    for escopas in ((1, 0), (0, 0)):
        leva = lances(cena(antes), joga(0, "Q♠ 7♦"), cena(visao("2♥", 3, "", levou=(2, 0), escopas=escopas)))[-1]
        assert leva.escopa == (escopas == (1, 0)) and leva.depois.escopas == escopas


def test_cartas_novas_na_mesma_rodada():
    depois = visao("5♣ 6♣ 7♣", 3, "7♦ 2♣", monte=4)
    cai, dar = lances(cena(visao("", 1, "7♦", vez=1)), joga(1, "2♣"), cena(depois))
    assert (cai.depois.outros, cai.depois.monte, cai.depois.mao) == ((0, 0), 10, ())
    assert dar.tipo == "dar" and dar.depois == cena(depois)


VIRADA = (visao("Q♠", 0, "7♦ 4♣ 3♠", 0, (20, 16), (1, 0), (3, 2)),
          visao("5♣ 6♣ 7♣", 3, "2♣ 3♣ 4♦ 5♦", 30, placar=(6, 3), rodada=1))


def test_a_ultima_jogada_da_rodada_aparece_inteira():
    cai, leva, fecha, dar = lances(cena(VIRADA[0]), joga(0, "Q♠ 7♦"), cena(VIRADA[1]))
    assert leva.depois.mesa == cs("4♣ 3♠") and leva.depois.pilhas == (22, 16) and leva.depois.escopas == (1, 0)
    assert not leva.escopa and leva.depois.placar == (3, 2)                 # os pontos só no fim da rodada
    f = fecha.depois
    assert (f.mesa, f.pilhas, f.monte, f.escopas, f.placar) == ((), (0, 0), 40, (0, 0), (6, 3))
    assert dar.depois == cena(VIRADA[1])


def test_no_fim_da_partida_nao_ha_cartas_novas():
    depois = visao("", 0, "", 0, (24, 16), (1, 0), (15, 2))
    tipos = [x.tipo for x in lances(cena(VIRADA[0]), joga(0, "Q♠ 7♦"), cena(depois))]
    assert tipos == ["jogar", "levar", "fechar"]


# ---------- onde e por onde ----------

def test_a_mesa_cabe_com_qualquer_tamanho():
    todas = [c(v + n) for n in "♣♥♠♦" for v in "A 2 3 4 5 6 7 Q J K".split()]
    for n in range(1, 41):
        itens = arrumar_mesa(todas[:n])
        assert [i.carta for i in itens] == todas[:n]
        assert all(achar(itens, (i.x + 5, i.y + 60)) == i for i in itens)
        assert min(i.x for i in itens) >= MARGEM and max(i.x for i in itens) + LARGA <= MARGEM + LARGURA_DA_MAO
        assert min(i.y for i in itens) >= 174 and max(i.y for i in itens) + ALTA < MAO_Y - 60
        assert len({i.y for i in itens}) == (1 if n <= CABEM else 2)
    assert arrumar_mesa(()) == []


def lugares(cartas):
    return {i.carta: (i.x, i.y) for i in arrumar_mesa(cartas)}


def test_a_carta_jogada_voa_e_as_outras_abrem_espaco():
    depois = visao("2♥ K♣", 3, "7♦ 4♣ 3♠ A♥ Q♠")
    [cai] = lances(cena(ANTES), joga(0, "Q♠"), cena(depois))
    velho, novo = lugares(ANTES.mesa["mesa"]), lugares(depois.mesa["mesa"])
    minha = next((i.x, i.y) for i in arrumar_mao(ANTES.mao) if i.carta == c("Q♠"))
    assert trajeto(cena(ANTES), cai) == [*((x, velho[x], novo[x]) for x in ANTES.mesa["mesa"]), (c("Q♠"), minha, novo[c("Q♠")])]
    dela = lances(cena(ANTES), joga(1, "J♠"), cena(visao("Q♠ 2♥ K♣", 2, "7♦ 4♣ 3♠ A♥ J♠")))[0]
    assert trajeto(cena(ANTES), dela)[-1][:2] == (c("J♠"), LEQUE[1])


def test_quem_leva_recebe_na_sua_pilha():
    for quem in (0, 1):
        depois = visao("2♥ K♣", 3, "4♣ 3♠ A♥", levou=(2 * (quem == 0), 2 * (quem == 1)))
        cai, leva = lances(cena(ANTES), joga(quem, "Q♠ 7♦"), cena(depois))
        voo = {x: ate for x, _, ate in trajeto(cai.depois, leva)}
        assert voo[c("Q♠")] == voo[c("7♦")] == PILHA[quem] and voo[c("4♣")] == lugares(cs("4♣ 3♠ A♥"))[c("4♣")]


def test_a_sobra_vai_para_onde_a_visao_mostra():
    fecha = lances(cena(VIRADA[0]), joga(0, "Q♠ 7♦"), cena(VIRADA[1]))[2]
    antes = lances(cena(VIRADA[0]), joga(0, "Q♠ 7♦"), cena(VIRADA[1]))[1].depois
    assert {ate for *_, ate in trajeto(antes, fecha)} == {MONTE}            # a visão já é da outra rodada
    fim = lances(cena(VIRADA[0]), joga(0, "Q♠ 7♦"), cena(visao("", 0, "", 0, (22, 18), (1, 0), (15, 2))))[2]
    assert {ate for *_, ate in trajeto(antes, fim)} == {PILHA[1]}           # aqui dá para ver


def test_as_cartas_novas_saem_do_monte():
    *_, fecha, dar = lances(cena(VIRADA[0]), joga(0, "Q♠ 7♦"), cena(VIRADA[1]))
    voo = trajeto(fecha.depois, dar)
    assert {de for _, de, _ in voo} == {MONTE} and len(voo) == 10
    assert sum(carta is None and ate == LEQUE[1] for carta, _, ate in voo) == 3     # as dela, de costas


def test_nenhuma_carta_em_dois_lugares():
    lista = lances(cena(VIRADA[0]), joga(0, "Q♠ 7♦"), cena(VIRADA[1]))
    antes = cena(VIRADA[0])
    for lance in lista:
        p, voo = parada(antes, lance), [x for x, *_ in trajeto(antes, lance)]
        assert not set(voo) & {*p.mao, *p.mesa}
        assert len(p.mao) + sum(p.outros) + len(p.mesa) + p.monte + sum(p.pilhas) + len(voo) == 40
        antes = lance.depois


# ---------- a partida ----------

def test_a_mesa_conta_ate_a_vez_voltar():
    r = RoteiroEscopa(lambda semente: MotorDeMentira(
        [(None, VIRADA[0]), (joga(0, "Q♠ 7♦"), VIRADA[1])], [joga(0, "Q♠ 7♦")]), 1)
    r.escolher(c("Q♠"))
    r.escolher(c("7♦"))
    assert r.pontos == () and r.cena.placar == (3, 2)
    assert ate_parar(r) == ["Você joga", "Você leva", "Fim da rodada", "Cartas novas"]
    assert r.cena == cena(VIRADA[1]) and r.pontos == (3, 1) and r.frase() == "Sua vez"
    r.rever()
    assert r.cena == cena(VIRADA[0])
    r.apressar()
    assert r.pontos == (3, 1) and r.cena == cena(VIRADA[1])


def test_apressar_nao_perde_os_pontos():
    r = partida(VIRADA[1], antes=VIRADA[0])
    r.jogar(joga(0, "Q♠ 7♦"))
    assert r.pontos == ()
    r.apressar()
    assert r.pontos == (3, 1)
    r.nova(3)
    assert r.pontos == ()


def test_os_pontos_aparecem_quando_a_rodada_fecha_e_ficam():
    seguinte = visao("6♣ 7♣", 3, "2♣ 3♣ 4♦ 5♦ 5♣", 30, placar=(6, 3), rodada=1)
    r = RoteiroEscopa(lambda semente: MotorDeMentira(
        [(None, VIRADA[0]), (joga(0, "Q♠ 7♦"), VIRADA[1]), (joga(0, "5♣"), seguinte)], [joga(0, "Q♠ 7♦")]), 1)
    r.jogar(joga(0, "Q♠ 7♦"))
    agora, vistos = 0.0, []
    while r.ocupada:
        r.passar_o_tempo(agora)
        vistos.append((r.frase(), r.pontos))
        agora += 0.1
    assert ("Fim da rodada", ()) in vistos and ("Cartas novas", (3, 1)) in vistos
    r.jogar(joga(0, "5♣"))
    r.apressar()
    assert r.pontos == (3, 1)


def test_rodada_sem_ponto_nenhum_tambem_fecha():
    antes, depois = visao("Q♠", 0, "7♦", 0, placar=(3, 2)), visao("5♣ 6♣ 7♣", 3, "2♣ 3♣ 4♦ 5♦", 30, placar=(3, 2), rodada=1)
    assert [x.tipo for x in lances(cena(antes), joga(0, "Q♠"), cena(depois))] == ["jogar", "fechar", "dar"]
    r = partida(depois, "Q♠", antes=antes)
    r.pontos = r.pontos_no_fim = (2, 1)
    r.jogar(joga(0, "Q♠"))
    r.apressar()
    assert r.pontos == (0, 0)


def test_a_carla_joga_e_a_escopa_aparece():
    r = RoteiroEscopa(lambda semente: MotorDeMentira(
        [(None, visao("2♥ K♣", 3, "4♣")), (joga(0, "2♥"), visao("K♣", 3, "4♣ 2♥", vez=1)),
         (joga(1, "J♠ 4♣ 2♥"), visao("K♣", 2, "", levou=(0, 3), escopas=(0, 1)))], [joga(0, "2♥")]), 1)
    r.jogar(joga(0, "2♥"))
    assert ate_parar(r) == ["Você joga", "Carla joga", "Escopa!"]


def test_as_frases_do_fim():
    for vencedor, frase, conta in ((0, "Você venceu", "você"), (1, "Carla venceu", "carla")):
        r = partida(visao("", 0, "", 0, (24, 16), (1, 0), (15, 2)), antes=VIRADA[0], vencedores=(vencedor,))
        r.jogar(joga(0, "Q♠ 7♦"))
        assert r.vitorias["partidas"] == 0
        ate_parar(r)
        assert r.frase() == frase and r.vitorias[conta] == r.vitorias["partidas"] == 1


def test_motor_sem_a_aula_vira_frase():
    def criar(semente):
        raise NotImplementedError("aula 21: escreva aqui")
    r = RoteiroEscopa(criar, 1)
    r.escolher(c("Q♠"))
    assert r.frase() == "Falta escrever uma parte do motor (aula 21)" and r.escolhidas == () and r.cabem() == set()


# ---------- a Carla da mesa ----------

def test_a_carla_prefere_escopa_depois_o_sete_depois_ouros_depois_cartas():
    v = visao("", 0, "7♦ 4♣ 3♠ 5♦ 2♦ 6♣")
    j = {t: joga(1, t) for t in ("Q♠", "Q♠ 4♣ 3♠", "Q♠ 7♦", "K♣ 5♦", "K♣ 4♣ 6♣", "K♣ 5♦ 2♦")}
    carla = Colega(random.Random(1))
    for pior, melhor in (("Q♠", "Q♠ 4♣ 3♠"), ("Q♠ 4♣ 3♠", "K♣ 5♦"), ("K♣ 5♦", "K♣ 5♦ 2♦"), ("K♣ 5♦ 2♦", "Q♠ 7♦")):
        assert carla.escolher(v, [j[pior], j[melhor]]) == j[melhor]
    v = visao("", 0, "4♣ 3♠")
    assert carla.escolher(v, [joga(1, "Q♠ 7♦"), joga(1, "Q♠ 4♣ 3♠")]) == joga(1, "Q♠ 4♣ 3♠")


def test_sem_captura_a_carla_sorteia():
    deixar = [joga(1, t) for t in ("Q♠", "2♥", "K♣")]
    assert {Colega(random.Random(s)).escolher(ANTES, deixar) for s in range(40)} == set(deixar)
