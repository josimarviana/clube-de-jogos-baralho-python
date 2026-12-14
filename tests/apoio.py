"""apoio.py: ajudantes dos testes do livro 3 (cartas por texto, invariantes e partidas aleatórias)."""
from __future__ import annotations

import random
from collections import Counter

from contrato import Carta, Motor


def c(texto: str) -> Carta:
    """c("7♥") é a carta 7 de copas."""
    return Carta.de_texto(texto)


def cs(texto: str) -> list[Carta]:
    """cs("7♥ 10♠ A♣") é a lista dessas cartas."""
    return [Carta.de_texto(t) for t in texto.split()]


def visiveis(visao) -> Counter:
    """As cartas que a visão mostra: a mão e as cartas abertas dos montes."""
    vistas = Counter(visao.mao)
    for monte in visao.mesa.values():
        vistas.update(c for c in monte if c is not None)
    return vistas


def fechadas(visao) -> int:
    """Quantas cartas a visão esconde: as viradas dos montes e as mãos dos outros."""
    return (sum(1 for monte in visao.mesa.values() for c in monte if c is None)
            + sum(visao.cartas_dos_outros.values()))


def conferir_invariantes(m, rng: random.Random, total: Counter | None = None) -> None:
    """As invariantes da seção 2 da especificação, num motor qualquer do livro 3."""
    assert isinstance(m, Motor)
    if total is None:
        total = Counter(m.baralho_completo())
    em_jogo = m.cartas_em_jogo()
    assert Counter(em_jogo) == total, "cartas sumiram ou se repetiram"
    assert len(em_jogo) == sum(total.values())
    vez = m.vez()
    for jogada in m.jogadas_legais():
        assert jogada.jogador == vez, f"{jogada} não é de quem tem a vez"
    for j in m.jogadores():
        v = m.visao(j)
        assert v.jogador == j
        escondidas = Counter(monte[i] for monte, pos in m.escondidas(j) for i in pos)
        assert visiveis(v) + escondidas == total, "a visão mostra carta escondida ou esconde carta aberta"
        assert fechadas(v) == sum(escondidas.values())
        amostra = m.amostrar(j, rng)
        assert amostra.visao(j) == v, "amostrar mudou o que o jogador vê"
        assert Counter(amostra.cartas_em_jogo()) == total


def assinatura(m):
    """Tudo o que se vê de fora: as visões de todos e onde está cada carta."""
    return (tuple(m.cartas_em_jogo()), tuple(m.visao(j) for j in m.jogadores()), m.vez())


def partida_aleatoria(m, semente: int, limite: int = 300, evitar: tuple[str, ...] = (),
                      conferir: bool = True):
    """Joga ao acaso até o fim (ou até `limite` jogadas), conferindo as invariantes
    depois de cada jogada; depois desfaz tudo e confere que voltou ao começo."""
    rng = random.Random(semente)
    marcas = [assinatura(m)]
    total = Counter(m.baralho_completo())
    if conferir:
        conferir_invariantes(m, rng, total)
    while not m.situacao().terminou and len(m.historico) < limite:
        jogadas = m.jogadas_legais()
        assert jogadas, "partida em andamento sem jogada legal"
        boas = [j for j in jogadas if j.tipo not in evitar] or jogadas
        jogada = rng.choice(boas)
        assert m.eh_legal(jogada)
        m.jogar(jogada)
        if conferir:
            conferir_invariantes(m, rng, total)
            marcas.append(assinatura(m))
    fim = m.copiar()
    if conferir:
        while m.historico:
            assert assinatura(m) == marcas[len(m.historico)], "desfazer não voltou ao estado anterior"
            m.desfazer()
        assert assinatura(m) == marcas[0]
    return fim
