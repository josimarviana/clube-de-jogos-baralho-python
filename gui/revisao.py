"""revisao.py: as perguntas que descobrem o que falta no motor de cada jogo. Não abre janela.

São perguntas rasas: "nada a escrever" não prova que o motor está certo. Quem confere são os testes.
"""
from __future__ import annotations


def _perguntas_21(semente: int):
    from baralho.cartas import novo_baralho, soma_21
    from baralho.vinte_e_um import VinteEUm
    from contrato import Carta, Jogada

    def depois_de_parar():
        motor = VinteEUm(semente=semente)
        motor.jogar(Jogada(0, "parar"))
        return motor.situacao().terminou

    def banca_na_visao():
        aberta, virada = VinteEUm(semente=semente).visao(0).mesa["banca"]
        return aberta is not None and virada is None

    return [
        ("novo_baralho()", "aula 03", lambda: len(novo_baralho()) == 52, "52 cartas"),
        ("soma_21(mão)", "aula 05",
         lambda: soma_21([Carta.de_texto("A♠"), Carta.de_texto("K♥")]) == 21, "21 com ás e rei"),
        ("VinteEUm.jogadores()", "aula 06", lambda: VinteEUm(semente=semente).jogadores() == (0,), "(0,)"),
        ("VinteEUm.vez()", "aula 06", lambda: VinteEUm(semente=semente).vez() == 0, "0"),
        ("VinteEUm.visao(0)", "aula 06", banca_na_visao, "a segunda carta da banca virada (None)"),
        ("VinteEUm.jogadas_legais()", "aula 06",
         lambda: [j.tipo for j in VinteEUm(semente=semente).jogadas_legais()] == ["pedir", "parar"],
         "pedir e parar"),
        ("VinteEUm: parar termina a partida", "aula 06", depois_de_parar, "situacao().terminou"),
    ]


def _perguntas_paciencia(semente: int):
    from baralho.paciencia import MesaDaPaciencia, Paciencia, pode_na_coluna, pode_na_fundacao
    from contrato import Carta, Jogada
    c = Carta.de_texto

    def comprar():
        motor = Paciencia(semente=semente)
        motor.jogar(Jogada(0, "comprar"))
        mesa = motor.visao(0).mesa
        return len(mesa["monte"]) == 21 and len(mesa["descarte"]) == 3

    def mover():
        mesa = MesaDaPaciencia.de_texto("coluna-1: 9♣ | 6♠\ncoluna-2: 7♥")
        mesa.mover("coluna-1", "coluna-2", c("6♠"))
        return len(mesa.colunas[0]) == 1 and len(mesa.colunas[1]) == 2

    def visao():
        mesa = Paciencia(semente=semente).visao(0).mesa
        return len(mesa["monte"]) == 24 and [len(mesa[f"coluna-{i}"]) for i in range(1, 8)] == [1, 2, 3, 4, 5, 6, 7]

    def desfazer():
        motor = Paciencia(semente=semente)
        antes = motor.visao(0)
        motor.jogar(Jogada(0, "comprar"))
        motor.desfazer()
        return motor.visao(0) == antes and not motor.historico

    return [
        ("pode_na_coluna(carta, coluna)", "aula 07",
         lambda: pode_na_coluna(c("6♠"), [c("7♥")]) and not pode_na_coluna(c("6♠"), [c("7♣")]), "6♠ no 7♥, e não no 7♣"),
        ("pode_na_fundacao(carta, fundação)", "aula 07",
         lambda: pode_na_fundacao(c("2♥"), [c("A♥")]) and not pode_na_fundacao(c("2♥"), []), "2♥ no A♥, e não na vazia"),
        ("MesaDaPaciencia.de_texto", "aula 08",
         lambda: len(MesaDaPaciencia.de_texto("monte: 7♥ 6♠").monte) == 2, "duas cartas no monte"),
        ("MesaDaPaciencia.mover(...)", "aula 10", mover, "o 6♠ em cima do 7♥"),
        ("Paciencia.visao(0)", "aula 10", visao, "24 no monte e colunas de 1 a 7"),
        ("Paciencia: comprar", "aula 10", comprar, "três cartas no descarte"),
        ("Paciencia.jogadas_legais()", "aula 10",
         lambda: "comprar" in [j.tipo for j in Paciencia(semente=semente).jogadas_legais()], "comprar entre elas"),
        ("Paciencia.situacao()", "aula 10", lambda: not Paciencia(semente=semente).situacao().terminou, "em andamento"),
        ("Paciencia.desfazer()", "aula 10", desfazer, "a mesa de antes"),
    ]


def _perguntas_burro(semente: int):
    from baralho.burro import Burro, forca_no_burro
    from baralho.roda import RodaDupla
    from contrato import Carta

    def roda():
        r = RodaDupla(range(3))
        r.avancar()
        r.remover(1)
        return list(r) == [2, 0]

    def visao():
        v = Burro(semente=semente).visao(0)
        return len(v.mao) == 5 and v.cartas_dos_outros == {1: 5, 2: 5, 3: 5} and len(v.mesa["monte"]) == 32

    def primeira():
        motor = Burro(semente=semente)
        motor.jogar(motor.jogadas_legais()[0])
        v = motor.visao(0)
        return motor.vez() == 1 and len(v.mao) == 4 and v.extras["vaza_de"] == (0,)

    return [
        ("RodaDupla: avancar e remover", "aula 13", roda, "2 e 0 na roda"),
        ("forca_no_burro(carta)", "aula 13",
         lambda: forca_no_burro(Carta.de_texto("A♠")) > forca_no_burro(Carta.de_texto("K♠")), "o ás acima do rei"),
        ("Burro.visao(0)", "aula 13", visao, "cinco cartas para cada um e 32 no monte"),
        ("Burro.jogadas_legais()", "aula 13",
         lambda: [j.tipo for j in Burro(semente=semente).jogadas_legais()] == ["jogar"] * 5, "as cinco cartas"),
        ("Burro: a primeira carta", "aula 13", primeira, "a carta na vaza e a vez do seguinte"),
        ("Burro.situacao()", "aula 13", lambda: not Burro(semente=semente).situacao().terminou, "em andamento"),
    ]


def _perguntas_escopa(semente: int):
    from baralho.escopa import Escopa, capturas, subconjuntos_que_somam, valor_na_escopa
    from contrato import Carta

    def c(texto):
        return Carta.de_texto(texto)

    def grupos(lista):
        return {frozenset(map(str, g)) for g in lista}

    def visao():
        v = Escopa(semente=semente).visao(0)
        return (len(v.mao), v.cartas_dos_outros, len(v.mesa["mesa"]), len(v.mesa["monte"])) == (3, {1: 3}, 4, 30)

    def primeira():
        motor = Escopa(semente=semente)
        motor.jogar(next(j for j in motor.jogadas_legais() if len(j.cartas) == 1))
        v = motor.visao(0)
        return motor.vez() == 1 and len(v.mao) == 2 and len(v.mesa["mesa"]) == 5

    return [
        ("valor_na_escopa(carta)", "aula 19", lambda: [valor_na_escopa(c(t)) for t in ("Q♠", "J♠")] == [8, 9],
         "8 na dama e 9 no valete"),
        ("subconjuntos_que_somam(cartas, alvo)", "aula 20",
         lambda: grupos(subconjuntos_que_somam([c("7♦"), c("4♣"), c("3♠")], 7)) == {frozenset({"7♦"}), frozenset({"4♣", "3♠"})},
         "o 7♦, e o 4♣ com o 3♠"),
        ("capturas(carta, mesa)", "aula 20", lambda: grupos(capturas(c("Q♠"), [c("7♦"), c("2♥")])) == {frozenset({"7♦"})},
         "a dama leva o 7♦"),
        ("Escopa.visao(0)", "aula 21", visao, "três cartas para cada um, 4 na mesa e 30 no monte"),
        ("Escopa.jogadas_legais()", "aula 21",
         lambda: sum(len(j.cartas) == 1 for j in Escopa(semente=semente).jogadas_legais()) == 3, "deixar cada uma das três"),
        ("Escopa: deixar uma carta", "aula 21", primeira, "cinco cartas na mesa e a vez da Carla"),
        ("Escopa.situacao()", "aula 21", lambda: not Escopa(semente=semente).situacao().terminou, "em andamento"),
    ]


def _perguntas_cacheta(semente: int):
    from baralho.cacheta import Cacheta
    from baralho.jogos import bate, eh_jogo, formas_de_bater
    from contrato import Carta

    def cs(texto):
        return [Carta.de_texto(t) for t in texto.split()]

    da_ana = cs("4♦ 4♥ 4♣ 4♠ 5♦ 6♦ 5♥ 6♥ 7♥")

    def nova():
        return Cacheta(semente=semente, jogadores=3)

    def visao():
        v = nova().visao(0)
        return (len(v.mao), v.cartas_dos_outros, len(v.mesa["lixo"]), len(v.mesa["monte"])) == (9, {1: 9, 2: 9}, 1, 76)

    def do_lixo():
        motor = nova()
        carta = motor.visao(0).mesa["lixo"][-1]
        motor.jogar(next(j for j in motor.jogadas_legais() if j.origem == "lixo"))
        v = motor.visao(0)
        return motor.vez() == 0 and carta in v.mao and len(v.mao) == 10 and not v.mesa["lixo"]

    def descartar():
        motor = nova()
        motor.jogar(motor.jogadas_legais()[0])
        motor.jogar(next(j for j in motor.jogadas_legais() if j.tipo == "descartar"))
        return motor.vez() == 1 and len(motor.visao(0).mao) == 9

    return [
        ("eh_jogo(cartas)", "aula 17", lambda: eh_jogo(cs("9♥ 10♥ J♥")) and not eh_jogo(cs("7♥ 7♥ 7♠")),
         "9♥ 10♥ J♥, e não 7♥ 7♥ 7♠"),
        ("bate(mão)", "aula 18", lambda: bate(da_ana) and not bate([*da_ana[:-1], *cs("K♠")]), "a mão da Ana"),
        ("formas_de_bater(mão)", "aula 18", lambda: sorted(map(len, formas_de_bater(da_ana)[0])) == [3, 3, 3],
         "três jogos de três"),
        ("Cacheta.visao(0)", "aula 18", visao, "nove cartas para cada uma, uma no lixo e 76 no monte"),
        ("Cacheta.jogadas_legais()", "aula 18",
         lambda: sorted(j.origem for j in nova().jogadas_legais()) == ["lixo", "monte"], "comprar do monte ou do lixo"),
        ("Cacheta: comprar do lixo", "aula 18", do_lixo, "a carta do lixo na sua mão, e a vez ainda sua"),
        ("Cacheta: descartar", "aula 18", descartar, "nove cartas e a vez da Ana"),
        ("Cacheta.situacao()", "aula 18", lambda: not nova().situacao().terminou, "em andamento"),
    ]


def _perguntas_buraco(semente: int):
    from baralho.buraco import Buraco, avaliar_jogo, eh_canastra, pontos_do_jogo
    from contrato import Carta, Jogada

    def cs(texto):
        return [Carta.de_texto(t) for t in texto.split()]

    def visao():
        v = Buraco(semente=semente).visao(0)
        montes = {m: len(c) for m, c in v.mesa.items()}
        return (len(v.mao), v.cartas_dos_outros, montes) == (
            11, {1: 11, 2: 11, 3: 11}, {"monte": 42, "lixo": 0, "morto-0": 11, "morto-1": 11})

    def descartar():
        motor = Buraco(semente=semente)
        motor.jogar(motor.jogadas_legais()[0])
        motor.jogar(next(j for j in motor.jogadas_legais() if j.tipo == "descartar"))
        v = motor.visao(0)
        return motor.vez() == 1 and len(v.mao) == 11 and len(v.mesa["lixo"]) == 1

    def motivo():
        motor = Buraco(semente=semente)
        cedo = Jogada(0, "descartar", motor.visao(0).mao[:1], destino="lixo")
        return bool(motor.motivo(cedo)) and motor.motivo(Jogada(0, "comprar", origem="monte")) is None

    return [
        ("avaliar_jogo(cartas)", "aula 25",
         lambda: [avaliar_jogo(cs(t)) for t in ("2♥ 3♥ 4♥", "3♥ * 5♥", "3♥ 4♥ 6♠")] == [(True, True), (True, False), (False, False)],
         "limpo, sujo e nenhum jogo"),
        ("eh_canastra(cartas)", "aula 25",
         lambda: eh_canastra(cs("4♥ 5♥ 6♥ 7♥ 8♥ 9♥ 10♥")) and not eh_canastra(cs("4♥ 5♥ 6♥")), "sete cartas ou mais"),
        ("pontos_do_jogo(cartas)", "aula 25", lambda: pontos_do_jogo(cs("4♠ 5♠ 6♠ 7♠ 8♠ 9♠ 10♠")) == 250, "250 na canastra"),
        ("Buraco.visao(0)", "aula 25", visao, "onze cartas para cada um, dois mortos e 42 no monte"),
        ("Buraco.jogadas_legais()", "aula 25",
         lambda: [j.origem for j in Buraco(semente=semente).jogadas_legais()] == ["monte"], "comprar do monte"),
        ("Buraco.motivo(jogada)", "aula 25", motivo, "um motivo para descartar antes de comprar"),
        ("Buraco: descartar", "aula 25", descartar, "uma carta no lixo e a vez do Bruno"),
        ("Buraco.situacao()", "aula 25", lambda: not Buraco(semente=semente).situacao().terminou, "em andamento"),
    ]


def _perguntas_truco(semente: int):
    from baralho.truco import (JogadorDoTruco, MaquinaDoTruco, RodaDoTruco, Truco, dupla, quem_leva,
                               vencedor_da_mao)
    from contrato import Carta, Jogada
    c = Carta.de_texto

    def roda():
        r = RodaDoTruco(1)
        r.jogou()
        return r.vez == 2 and r.pe == 0

    def visao():
        v = Truco(semente=semente).visao(0)
        return (len(v.mao), v.cartas_dos_outros, len(v.mesa["monte"])) == (3, {1: 3, 2: 3, 3: 3}, 28)

    def maquina():
        m = MaquinaDoTruco()
        m.pedir(0)
        m.aceitar(1)
        return m.valor == 3 and m.pode("pedir", 1) and not m.pode("pedir", 0)

    def correr():
        motor = Truco(semente=semente)
        motor.jogar(Jogada(0, "trucar"))
        motor.jogar(Jogada(1, "correr"))
        return motor.visao(0).placar == {0: 1, 1: 0} and motor.vez() == 1

    def jogador():
        motor = Truco(semente=semente)
        legais = motor.jogadas_legais()
        return JogadorDoTruco().escolher(motor.visao(0), legais) in legais

    return [
        ("dupla(jogador)", "aula 26", lambda: [dupla(j) for j in range(4)] == [0, 1, 0, 1], "0, 1, 0 e 1"),
        ("RodaDoTruco: vez e pe", "aula 26", roda, "a vez do 2, com o 0 no pé"),
        ("quem_leva(vaza)", "aula 27",
         lambda: quem_leva([(0, c("3♥")), (1, c("4♣")), (2, c("A♥")), (3, c("K♦"))]) == 1, "o zap leva"),
        ("vencedor_da_mao(resultados)", "aula 27",
         lambda: vencedor_da_mao([0, 1, 0]) == 0 and vencedor_da_mao([0]) == "segue", "duas vazas ganham"),
        ("MaquinaDoTruco: pedir e aceitar", "aula 28", maquina, "a mão vale 3, e só a outra dupla pode pedir seis"),
        ("Truco.visao(0)", "aula 28", visao, "três cartas para cada um e 28 no monte"),
        ("Truco.jogadas_legais()", "aula 28",
         lambda: [j.tipo for j in Truco(semente=semente).jogadas_legais()] == ["jogar"] * 3 + ["trucar"],
         "as três cartas e o truco"),
        ("Truco: correr", "aula 28", correr, "1 tento para quem pediu, e o Bruno começa"),
        ("JogadorDoTruco.escolher(...)", "aula 28", jogador, "uma das jogadas legais"),
        ("Truco.situacao()", "aula 28", lambda: not Truco(semente=semente).situacao().terminou, "em andamento"),
    ]


def _perguntas_poquer(semente: int):
    import random

    from baralho.poquer import Poquer, chance_de_vencer, dividir_pote, melhor_mao, nome_da_mao, potes
    from contrato import Carta, Jogada

    def cartas(texto):
        return [Carta.de_texto(t) for t in texto.split()]

    def nova():
        return Poquer(semente=semente, jogadores=4)

    def visao():
        v = nova().visao(0)
        return (len(v.mao), v.mesa["mesa"], v.extras["pote"], v.extras["maior"]) == (2, (), 30, 20)

    def pagar():
        motor = nova()
        motor.jogar(Jogada(motor.vez(), "pagar"))
        return motor.vez() == 0 and motor.visao(0).placar[3] == 980

    def apostar():
        motor = nova()
        motor.jogar(Jogada(3, "apostar", valor=70))
        return motor.visao(0).extras["maior"] == 70

    def correr():
        motor = nova()
        for _ in range(3):
            motor.jogar(Jogada(motor.vez(), "correr"))
        return sum(motor.fichas) + sum(motor.investido) == 4000 and motor.visao(0).extras["botao"] == 1

    return [
        ("nome_da_mao(mão)", "aula 29", lambda: nome_da_mao(cartas("7♠ 7♥ 7♦ 2♣ 2♠")) == "full house", "full house"),
        ("melhor_mao(sete cartas)", "aula 31",
         lambda: melhor_mao(cartas("A♠ A♥ 7♦ 7♣ 2♠ 3♥ 7♠"))[0] == (6, 7, 14), "o full house de setes"),
        ("dividir_pote(pote, vencedores)", "aula 31", lambda: dividir_pote(100, 3) == [34, 33, 33], "34, 33 e 33"),
        ("chance_de_vencer(...)", "aula 31",
         lambda: chance_de_vencer(cartas("A♠ K♠"), cartas("Q♠ J♠ 10♠ 2♥ 3♦"), 3, random.Random(1), 5) == 1.0, "100%"),
        ("potes(investido, ativos)", "aula 32",
         lambda: potes([50, 200, 200], [0, 1, 2]) == [(150, [0, 1, 2]), (300, [1, 2])], "duas camadas"),
        ("Poquer.visao(0)", "aula 32", visao, "duas cartas suas, a mesa vazia e 30 no pote"),
        ("Poquer.jogadas_legais()", "aula 32",
         lambda: {j.tipo for j in nova().jogadas_legais()} == {"correr", "pagar", "apostar"}, "correr, pagar e apostar"),
        ("Poquer: pagar", "aula 32", pagar, "a vez passa, e quem pagou fica com 980"),
        ("Poquer: apostar 70", "aula 32", apostar, "70 é a aposta a igualar"),
        ("Poquer: todos correm", "aula 32", correr, "o pote pago, e o botão com o Bruno"),
        ("Poquer.situacao()", "aula 32", lambda: not nova().situacao().terminou, "em andamento"),
    ]


PERGUNTAS = {"21": _perguntas_21, "Paciência": _perguntas_paciencia, "Burro": _perguntas_burro,
             "Escopa": _perguntas_escopa, "Cacheta": _perguntas_cacheta, "Buraco": _perguntas_buraco, "Truco": _perguntas_truco,
             "Pôquer": _perguntas_poquer}


def faltas(semente: int = 0, jogo: str = "21") -> list[str]:
    """Uma linha para cada parte que falta ou que responde outra coisa. Vazia se nada falta."""
    try:
        perguntas = PERGUNTAS[jogo](semente)
    except Exception as erro:
        return [f"o motor não abre: {type(erro).__name__}: {erro}"]
    lista = []
    for nome, aula, pergunta, esperado in perguntas:
        try:
            if not pergunta():
                lista.append(f"{nome}, {aula}: esperava {esperado}")
        except NotImplementedError as erro:
            onde = str(erro).replace(": escreva aqui", "")
            lista.append(f"{nome}, {aula}: falta escrever" + (f" ({onde})" if onde not in ("", aula) else ""))
        except Exception as erro:
            lista.append(f"{nome}, {aula}: {type(erro).__name__}: {erro}")
    return lista
