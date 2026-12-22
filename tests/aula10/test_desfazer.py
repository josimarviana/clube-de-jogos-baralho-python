"""Aula 10. O desfazer da Mesa: a pilha de fotos guarda tudo o que a jogada muda."""
from pathlib import Path

import pytest
from apoio import assinatura, c, cs
from contrato import Jogada, JogadaIlegal

from baralho.paciencia import REGRAS, MesaDaPaciencia, Paciencia

ESTADO = (Path(__file__).parents[2] / "examples" / "estados" / "paciencia-meio.txt").read_text(encoding="utf-8")
SEM_MONTE = "\n".join("monte:" if linha.startswith("monte:") else linha for linha in ESTADO.splitlines())


@pytest.fixture(params=list(REGRAS))
def regras(request):
    return REGRAS[request.param]


def partida(regras, texto=ESTADO):
    return Paciencia(regras, mesa=MesaDaPaciencia.de_texto(texto, regras))


def mover(origem, destino, carta=None):
    return Jogada(0, "mover", (c(carta),) if carta else (), origem, destino)


def test_desfazer_vira_a_carta_de_volta(regras):
    m = partida(regras)
    m.jogar(mover("coluna-3", "coluna-2", "7♥"))      # o 9♦ fica aberto
    assert m.mesa.viradas[2] == 1
    m.desfazer()
    assert m.mesa.colunas[2] == cs("3♠ 9♦ 7♥ 6♠") and m.mesa.viradas[2] == 2
    assert m.mesa.colunas[1] == cs("4♣ 8♠")


def test_desfazer_a_volta_do_monte(regras):
    m = partida(regras, SEM_MONTE)
    descarte = list(m.mesa.descarte)
    m.jogar(Jogada(0, "comprar"))                     # monte vazio: o descarte volta
    assert m.mesa.passagem == 2 and not m.mesa.descarte
    m.desfazer()
    assert m.mesa.descarte == descarte and not m.mesa.monte and m.mesa.passagem == 1


def test_desfaz_do_ultimo_para_o_primeiro(regras):
    m = partida(regras)
    jogadas = [mover("coluna-3", "coluna-2", "7♥"), mover("coluna-5", "coluna-4"),
               mover("coluna-5", "fundacao-♣"), Jogada(0, "comprar")]
    fotos = [assinatura(m)]
    for j in jogadas:
        m.jogar(j)
        fotos.append(assinatura(m))
    for k in range(len(jogadas), 0, -1):
        assert m.historico == tuple(jogadas[:k]) and assinatura(m) == fotos[k]
        m.desfazer()
    assert assinatura(m) == fotos[0] and m.historico == ()


def test_jogada_recusada_nao_entra_na_pilha(regras):
    m = partida(regras)
    m.jogar(mover("coluna-5", "coluna-4"))
    depois = assinatura(m)
    with pytest.raises(JogadaIlegal):
        m.jogar(mover("descarte", "coluna-2"))         # 7♠ sobre o 8♠
    assert assinatura(m) == depois and len(m.historico) == 1
    m.desfazer()
    assert m.mesa.colunas[4] == cs("5♦ 3♣ K♥") and m.mesa.colunas[3] == []


def test_a_copia_tem_a_sua_propria_pilha(regras):
    m = partida(regras)
    m.jogar(mover("coluna-5", "coluna-4"))
    m.jogar(mover("coluna-5", "fundacao-♣"))
    copia = m.copiar()
    m.desfazer()
    m.desfazer()
    assert len(copia.historico) == 2 and copia.mesa.fundacoes[c("3♣").naipe][-1] == c("3♣")
    copia.desfazer()
    assert copia.mesa.colunas[4] == cs("5♦ 3♣") and m.mesa.colunas[4] == cs("5♦ 3♣ K♥")
