"""Aula 32. A noite da Mesa: um programa só para os oito jogos, pelo contrato."""
import random
from collections import deque

import pytest
from apoio import assinatura, cs
from contrato import Jogada, JogadaIlegal, Jogador, Motor, Situacao, Visao

from baralho.cartas import novo_baralho
from baralho.mesa import JOGOS, Sorteado, abrir, conduzir, mostrar, palpites, resultado
from baralho.truco import JogadorDoTruco
from baralho.vinte_e_um import VinteEUm

NOMES = {"banca": "a banca", 0: "Ana", 1: "Bruno", 2: "Carla", 3: "o professor"}
TODOS = [(jogo, regra) for jogo, (_, regras) in JOGOS.items() for regra in regras]


def sorteados(m, semente=0):
    rng = random.Random(semente)
    return {j: Sorteado(rng) for j in m.jogadores()}


class Palitos:
    """Um jogo que não está em JOGOS: tira-se 1 ou 2, e quem tira o último perde."""

    def __init__(self, palitos=7):
        self.palitos, self._vez, self.feitas = palitos, 0, []

    def jogadores(self): return (0, 1)
    def vez(self): return self._vez
    def visao(self, j): return Visao(j, self._vez, (), {}, {}, {}, {"palitos": self.palitos})
    def jogadas_legais(self): return [Jogada(self._vez, "tirar", valor=n) for n in (1, 2) if n <= self.palitos]

    def jogar(self, jogada):
        self.palitos -= jogada.valor
        self.feitas.append(jogada)
        self._vez = 1 - self._vez

    def situacao(self): return Situacao(self.palitos == 0, (self._vez,) if self.palitos == 0 else ())


# ---------- abrir ----------

@pytest.mark.parametrize("jogo, regra", TODOS)
def test_abre_cada_jogo_com_cada_regra(jogo, regra):
    m = abrir(jogo, 3, regra)
    classe, regras = JOGOS[jogo]
    assert type(m) is classe and isinstance(m, Motor) and m.regras == regras[regra]
    assert len(m.jogadores()) == m.regras.jogadores_min
    assert m.jogadas_legais()


def test_a_noite_tem_oito_jogos():
    assert set(JOGOS) == {"21", "paciencia", "burro", "cacheta", "escopa", "buraco", "truco", "poquer"}


def test_abre_com_mais_gente():
    assert len(abrir("burro", pessoas=5).jogadores()) == 5
    assert len(abrir("poquer", pessoas=9).jogadores()) == 9
    assert len(abrir("truco", pessoas=4).jogadores()) == 4      # número fixo, e é esse mesmo


@pytest.mark.parametrize("jogo, pessoas", [("burro", 2), ("burro", 7), ("truco", 3), ("21", 2), ("poquer", 0)])
def test_recusa_gente_de_mais_ou_de_menos(jogo, pessoas):
    with pytest.raises(ValueError):
        abrir(jogo, pessoas=pessoas)


def test_nome_errado_mostra_os_que_existem():
    with pytest.raises(ValueError, match="escopa"):
        abrir("bridge")
    with pytest.raises(ValueError, match="paulista"):
        abrir("truco", regra="carioca")


def test_a_semente_decide_as_cartas():
    assert abrir("escopa", 5).visao(0) == abrir("escopa", 5).visao(0) != abrir("escopa", 6).visao(0)


# ---------- conduzir ----------

@pytest.mark.parametrize("jogo", ["21", "paciencia", "burro", "truco", "poquer"])
def test_leva_ate_o_fim(jogo):
    m = abrir(jogo, 2)
    s = conduzir(m, sorteados(m))
    assert s.terminou and s == m.situacao()


@pytest.mark.parametrize("jogo", list(JOGOS))
def test_o_limite_conta_desta_chamada(jogo):
    m = abrir(jogo, 8)
    conduzir(m, sorteados(m), limite=0)
    assert len(m.historico) == 0
    conduzir(m, sorteados(m), limite=1)
    assert len(m.historico) == 1
    if not m.situacao().terminou:
        conduzir(m, sorteados(m), limite=1)
        assert len(m.historico) == 2


def test_quem_joga_recebe_a_propria_visao_e_nunca_o_motor():
    class Curioso:
        def escolher(self, visao, jogadas):
            assert isinstance(visao, Visao) and visao.jogador == visao.vez
            assert jogadas and all(isinstance(j, Jogada) and j.jogador == visao.vez for j in jogadas)
            return jogadas[-1]
    m = abrir("escopa", 1)
    conduzir(m, {0: Curioso(), 1: Curioso()}, limite=60)
    assert len(m.historico) == 60


def test_a_mesma_pessoa_pode_jogar_de_novo():
    m = abrir("buraco", 1)
    quem = []
    conduzir(m, sorteados(m), 40, lambda jogada, motor: quem.append(jogada.jogador))
    assert len(quem) == 40 and any(a == b for a, b in zip(quem, quem[1:]))


def test_avisa_depois_de_cada_jogada():
    m = abrir("burro", 1)
    vistas = []
    conduzir(m, sorteados(m), 25, lambda jogada, motor: vistas.append((jogada, len(motor.historico))))
    assert [j for j, _ in vistas] == list(m.historico)
    assert [n for _, n in vistas] == list(range(1, 26))


def test_cadeira_vazia_nao_comeca():
    m = abrir("truco", 1)
    with pytest.raises(ValueError):
        conduzir(m, {0: Sorteado(random.Random(0))})
    assert m.historico == ()


def test_jogada_ilegal_sobe():
    class Teimoso:
        def escolher(self, visao, jogadas):
            return Jogada(visao.jogador, "voar")
    m = abrir("escopa", 1)
    antes = assinatura(m)
    with pytest.raises(JogadaIlegal):
        conduzir(m, {0: Teimoso(), 1: Teimoso()})
    assert assinatura(m) == antes


def test_partida_acabada_nao_pergunta_nada():
    m = abrir("21", 1)
    m.jogar(Jogada(0, "parar"))
    assert conduzir(m, {0: None}) == m.situacao()


def test_um_jogo_que_ninguem_previu():
    m = Palitos(7)
    s = conduzir(m, sorteados(m))
    assert s.terminou and sum(j.valor for j in m.feitas) == 7
    assert s.vencedores == (1 - m.feitas[-1].jogador,)


def test_a_ia_do_truco_senta_sem_mudar_nada():
    m = abrir("truco", 28)
    ia = JogadorDoTruco()
    s = conduzir(m, {j: ia for j in range(4)})
    assert s.terminou and len(s.vencedores) == 2


def test_o_sorteado_usa_so_o_rng_que_recebeu():
    a, b = abrir("poquer", 3), abrir("poquer", 3)
    conduzir(a, sorteados(a, 5), 60)
    random.seed(99)
    conduzir(b, sorteados(b, 5), 60)
    assert a.historico == b.historico
    assert isinstance(Sorteado(random.Random(0)), Jogador)


# ---------- o telão ----------

@pytest.mark.parametrize("situacao, frase", [
    (Situacao(False, (), {0: 5, 1: 9}), "em andamento"),
    (Situacao(True, (), {0: 20}), "ninguém venceu"),
    (Situacao(True, (0,), {0: 12, 1: 15}), "venceu Ana"),                         # o placar não decide
    (Situacao(True, (0, 2), {0: 12, 1: 7}), "venceram Ana e Carla"),
    (Situacao(True, (0, 2, 3), {0: 0, 1: 9, 2: 0, 3: 0}), "venceram Ana, Carla e o professor"),
    (Situacao(True, ("banca",), {0: 24}), "venceu a banca"),
    (Situacao(True, (7,), {}), "venceu 7"),
])
def test_resultado(situacao, frase):
    assert resultado(situacao, NOMES) == frase


def test_o_burro_nao_e_coroado():
    m = abrir("burro", 18, pessoas=4)
    s = conduzir(m, sorteados(m, 18))
    burro = m.burro()
    assert max(s.placar, key=s.placar.get) == burro
    assert NOMES[burro] not in resultado(s, NOMES)


def test_mostrar_do_vinte_e_um():
    m = VinteEUm()
    m.mao, m.banca = cs("A♠ 6♥"), cs("7♥ K♣")
    assert mostrar(m.visao(0), NOMES) == "banca: 7♥ + 1 virada\nsapato: 48 viradas\nsua mão: A♠ 6♥"


def test_mostrar_montes_vazios_e_gente():
    v = Visao(1, 1, (), {0: 1, 2: 3}, {"mesa": (), "vaza": tuple(cs("K♦ 2♦"))}, {})
    assert mostrar(v, NOMES) == "mesa: -\nvaza: K♦ 2♦\nAna: 1 carta\nCarla: 3 cartas"


@pytest.mark.parametrize("jogo", list(JOGOS))
def test_mostrar_nao_conta_o_que_a_pessoa_nao_ve(jogo):
    m = abrir(jogo, 4)
    conduzir(m, sorteados(m, 4), 1)
    if m.situacao().terminou:
        return
    eu, rng = m.vez(), random.Random(1)
    texto = mostrar(m.visao(eu), NOMES)
    for _ in range(5):
        assert mostrar(m.amostrar(eu, rng).visao(eu), NOMES) == texto


# ---------- palpites ----------

def vinte_e_um(mao, sapato=""):
    m = VinteEUm()
    m.mao, m.banca = cs(mao), cs("7♥ 9♣")
    usadas = {*m.mao, *m.banca}
    primeiras = cs(sapato)
    m.sapato = deque(primeiras + [c for c in novo_baralho() if c not in usadas and c not in primeiras])
    return m


@pytest.mark.parametrize("mao, melhor", [("K♠ Q♠", "parar"), ("5♠ 6♠", "pedir"), ("A♠ K♠", "parar")])
def test_palpite_no_vinte_e_um(mao, melhor):
    notas = palpites(vinte_e_um(mao), random.Random(3), 300)
    assert notas[0][1].tipo == melhor and len(notas) == 2
    assert notas[0][0] > notas[1][0] and all(0 <= p <= 1 for p, _ in notas)


def test_o_palpite_nao_espia():
    # a próxima carta é o A♣: quem espia pede com 20 e faz 21
    p = dict((j.tipo, nota) for nota, j in palpites(vinte_e_um("K♠ Q♠", "A♣"), random.Random(3), 300))
    assert p["parar"] > 0.6 and p["pedir"] < 0.3


@pytest.mark.parametrize("jogo", ["21", "burro", "truco", "poquer"])
def test_palpites_nao_mexem_na_partida(jogo):
    m = abrir(jogo, 6)
    antes, legais = assinatura(m), m.jogadas_legais()
    notas = palpites(m, random.Random(1), 3, 40)
    assert assinatura(m) == antes and m.historico == ()
    assert sorted(map(str, legais)) == sorted(str(j) for _, j in notas)
    assert [p for p, _ in notas] == sorted((p for p, _ in notas), reverse=True)


def test_sem_fim_vale_meio():
    m = abrir("cacheta", 1)
    notas = palpites(m, random.Random(1), 2, limite=3)
    assert [p for p, _ in notas] == [0.5] * len(m.jogadas_legais())


def test_no_empate_fica_a_ordem_das_legais():
    m = abrir("poquer", 1, pessoas=3)
    assert [j for _, j in palpites(m, random.Random(1), 1, limite=0)] == m.jogadas_legais()


class DuasPortas:
    """Uma jogada só: a porta 1 dá a vitória à dupla 0 e 2; a porta 2, à dupla 1 e 3."""
    porta = 0

    def jogadores(self): return (0, 1, 2, 3)
    def vez(self): return 2
    def visao(self, j): return Visao(j, 2, (), {}, {}, {})
    def jogadas_legais(self): return [] if self.porta else [Jogada(2, "abrir", valor=n) for n in (2, 1)]
    def jogar(self, jogada): self.porta = jogada.valor
    def situacao(self): return Situacao(self.porta > 0, {0: (), 1: (0, 2), 2: (1, 3)}[self.porta])

    def copiar(self):
        c = DuasPortas()
        c.porta = self.porta
        return c

    def amostrar(self, jogador, rng): return self.copiar()


def test_cada_um_da_dupla_vencedora_conta_um():
    assert [(p, j.valor) for p, j in palpites(DuasPortas(), random.Random(0), 4)] == [(1.0, 1), (0.0, 2)]


def test_palpites_sem_sentido():
    m = abrir("21", 1)
    with pytest.raises(ValueError):
        palpites(m, random.Random(0), 0)
    m.jogar(Jogada(0, "parar"))
    assert palpites(m, random.Random(0), 5) == []
