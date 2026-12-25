"""Aula 18. Backtracking: dividir a mão inteira em jogos, com tentativa e volta."""
import random
import signal
from collections import Counter
from itertools import combinations

import pytest
from apoio import cs

from contrato import VALORES, Carta, Naipe
from baralho.jogos import bate, eh_jogo, formas_de_bater

DA_ANA = "4♦ 4♥ 4♣ 4♠ 5♦ 6♦ 5♥ 6♥ 7♥"


@pytest.fixture(autouse=True)
def no_maximo_cinco_segundos():
    """Falha em vez de travar. No Windows, que não tem o SIGALRM, roda sem a proteção."""
    if not hasattr(signal, "SIGALRM"):
        yield
        return

    def estourou(*_):
        raise AssertionError("mais de 5 s: o programa volta assim que um grupo não é jogo?")

    antigo = signal.signal(signal.SIGALRM, estourou)
    signal.alarm(5)
    try:
        yield
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, antigo)


def em_conjunto(formas):
    """As formas sem ligar para a ordem dos jogos nem das cartas dentro deles."""
    return sorted(sorted(sorted(map(str, jogo)) for jogo in forma) for forma in formas)


def forma(texto):
    """forma("4♥ 5♥ 6♥ | 8♣ 8♥ 8♦") é uma forma de bater escrita à mão."""
    return [cs(jogo) for jogo in texto.split("|")]


def conferir(mao, formas, jogos=3):
    """Cada forma usa a mão inteira, cada carta uma vez, e só tem jogos."""
    for f in formas:
        assert len(f) == jogos and all(eh_jogo(list(jogo)) for jogo in f)
        assert Counter(k for jogo in f for k in jogo) == Counter(mao)


def todos_os_jogos():
    trincas = [[Carta(v, n) for n in tres] for v in VALORES for tres in combinations(Naipe, 3)]
    sequencias = [[Carta(v, n) for v in VALORES[i:i + 3]] for n in Naipe for i in range(11)]
    return trincas + sequencias


def mao_que_bate(rng, jogos):
    """Uma mão montada com jogos prontos e embaralhada, com cartas de dois baralhos."""
    while True:
        mao = [k for jogo in rng.sample(todos_os_jogos(), jogos) for k in jogo]
        if max(Counter(mao).values()) <= 2:
            rng.shuffle(mao)
            return mao


# ---------- normais ----------

def test_a_mao_da_ana():
    mao = cs(DA_ANA)
    assert bate(mao)
    assert em_conjunto(formas_de_bater(mao)) == em_conjunto([forma("4♦ 5♦ 6♦ | 4♥ 4♣ 4♠ | 5♥ 6♥ 7♥")])


def test_a_ordem_da_mao_nao_muda_a_resposta():
    rng = random.Random(18)
    mao = cs(DA_ANA)
    for _ in range(50):
        rng.shuffle(mao)
        assert bate(mao) and len(formas_de_bater(mao)) == 1


@pytest.mark.parametrize("texto, esperadas", [
    ("4♥ 5♥ 6♥ 4♠ 5♠ 6♠ 4♦ 5♦ 6♦", ["4♥ 5♥ 6♥ | 4♠ 5♠ 6♠ | 4♦ 5♦ 6♦", "4♥ 4♠ 4♦ | 5♥ 5♠ 5♦ | 6♥ 6♠ 6♦"]),
    ("4♥ 5♥ 6♥ 7♥ 4♠ 4♦ 4♣ 8♣ 8♥ 8♦", ["4♥ 5♥ 6♥ 7♥ | 4♠ 4♦ 4♣ | 8♣ 8♥ 8♦",
                                       "5♥ 6♥ 7♥ | 4♥ 4♠ 4♦ 4♣ | 8♣ 8♥ 8♦"]),
])
def test_duas_formas_de_bater(texto, esperadas):
    formas = formas_de_bater(cs(texto))
    conferir(cs(texto), formas)
    assert em_conjunto(formas) == em_conjunto(map(forma, esperadas))


@pytest.mark.parametrize("texto", ["4♥ 5♥ 7♥ 8♠ 8♦ 8♣ J♣ Q♣ K♣", "6♥ 4♦ 6♦ 4♥ 5♦ 5♦ 7♥ J♠ 4♣",
                                   "4♥ 4♠ 4♦ 4♣ 5♥ 6♥ 7♥ 5♦ 9♦"])
def test_mao_que_nao_bate(texto):
    assert not bate(cs(texto)) and formas_de_bater(cs(texto)) == []


@pytest.mark.parametrize("texto", ["4♥ * 6♥ 8♠ 8♦ 8♣ J♣ Q♣ K♣", "4♥ 5♥ 6♥ 8♠ * 8♣ J♣ * K♣"])
def test_o_coringa_completa_a_mao(texto):
    assert bate(cs(texto))
    conferir(cs(texto), formas_de_bater(cs(texto)))


def test_maos_montadas_com_jogos_prontos_batem():
    rng = random.Random(9)
    for _ in range(100):
        mao = mao_que_bate(rng, 3)
        formas = formas_de_bater(mao)
        assert bate(mao) and formas
        conferir(mao, formas)


def test_igual_a_conferir_as_280_divisoes():
    """Confere com o jeito mais lento e mais simples: todas as divisões de nove cartas em três trios."""
    def divisoes(posicoes):
        if not posicoes:
            yield []
            return
        for outras in combinations(posicoes[1:], 2):
            resto = [p for p in posicoes[1:] if p not in outras]
            for d in divisoes(resto):
                yield [(posicoes[0], *outras)] + d

    todas = list(divisoes(list(range(9))))
    assert len(todas) == 280
    rng = random.Random(7)
    juntos = [jogo for jogo in todos_os_jogos() if all(k.valor in ("4", "5", "6", "7") for k in jogo)]
    batem = 0
    for _ in range(80):
        mao = [k for jogo in rng.sample(juntos, 3) for k in jogo]
        mao[0] = rng.choice(mao + 9 * [mao[0]])                  # às vezes, uma carta trocada
        rng.shuffle(mao)
        certas = {str(sorted(sorted(str(mao[p]) for p in trio) for trio in d)) for d in todas
                  if all(eh_jogo([mao[p] for p in trio]) for trio in d)}
        formas = formas_de_bater(mao)
        assert {str(f) for f in em_conjunto(formas)} == certas and len(formas) == len(certas)
        assert bate(mao) == bool(certas)
        batem += bool(certas)
    assert 20 < batem < 80


# ---------- limites ----------

def test_carta_repetida_nao_repete_a_forma():
    mao = cs("5♦ 5♦ 4♦ 6♦ 4♦ 6♦ K♥ K♣ K♠")
    formas = formas_de_bater(mao)
    conferir(mao, formas)
    assert len(formas) == 1, "as cartas iguais dos dois baralhos dão a mesma forma"


def test_uma_sequencia_longa_se_divide_em_tres():
    mao = cs("A♥ 2♥ 3♥ 4♥ 5♥ 6♥ 7♥ 8♥ 9♥")
    assert em_conjunto(formas_de_bater(mao)) == em_conjunto([forma("A♥ 2♥ 3♥ | 4♥ 5♥ 6♥ | 7♥ 8♥ 9♥")])


@pytest.mark.parametrize("texto", ["", "4♥ 5♥ 6♥", "4♥ 5♥ 6♥ 8♠ 8♦ 8♣", "4♥ 5♥ 6♥ 8♠ 8♦ 8♣ J♣ Q♣"])
def test_cartas_de_menos_nao_batem(texto):
    assert not bate(cs(texto)) and formas_de_bater(cs(texto)) == []


def test_sobrar_uma_carta_nao_e_bater():
    assert not bate(cs("4♥ 5♥ 6♥ 8♠ 8♦ 8♣ J♣ Q♣ K♣ 2♦")), "a mão inteira, sem sobra"


def test_outro_numero_de_jogos():
    assert bate(cs("4♥ 5♥ 6♥"), jogos=1)
    assert bate(cs("4♥ 5♥ 6♥ 7♥ 4♠ 4♦ 4♣"), jogos=2) and not bate(cs("4♥ 5♥ 6♥ 7♥ 4♠ 4♦ 4♣"), jogos=3)
    assert len(formas_de_bater(cs("4♥ 5♥ 6♥ 7♥ 4♠ 4♦ 4♣"), jogos=2)) == 2


def test_a_mao_recebida_nao_muda():
    mao = cs(DA_ANA)
    bate(mao)
    formas_de_bater(mao)
    assert mao == cs(DA_ANA), "quem tenta e volta trabalha numa cópia"


def test_dezoito_cartas_sem_olhar_todas_as_divisoes():
    """São 190.590.400 divisões. Quem volta no primeiro grupo que não é jogo responde na hora."""
    rng = random.Random(3)
    for _ in range(10):
        mao = mao_que_bate(rng, 6)
        assert bate(mao, jogos=6)
        trocada = [rng.choice(mao)] + mao[1:]          # uma carta no lugar de outra
        assert bate(trocada, jogos=6) == bool(formas_de_bater(trocada, jogos=6))


# ---------- inválidos ----------

@pytest.mark.parametrize("texto", ["4♥ 4♥ 4♠ 8♠ 8♦ 8♣ J♣ Q♣ K♣", "Q♥ K♥ A♥ 8♠ 8♦ 8♣ J♣ Q♣ K♣",
                                   "4♥ 5♠ 6♥ 8♠ 8♦ 8♣ J♣ Q♣ K♣"])
def test_grupo_que_parece_jogo_nao_serve(texto):
    assert not bate(cs(texto)) and formas_de_bater(cs(texto)) == []
