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


def faltas(semente: int = 0, jogo: str = "21") -> list[str]:
    """Uma linha para cada parte que falta ou que responde outra coisa. Vazia se nada falta."""
    try:
        perguntas = (_perguntas_21 if jogo == "21" else _perguntas_paciencia)(semente)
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
