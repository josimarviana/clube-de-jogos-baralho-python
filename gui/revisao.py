"""revisao.py: as perguntas que descobrem o que falta no motor do 21. Não abre janela.

São perguntas rasas: "nada a escrever" não prova que o motor está certo. Quem confere são os testes.
"""
from __future__ import annotations


def _perguntas(semente: int):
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


def faltas(semente: int = 0) -> list[str]:
    """Uma linha para cada parte que falta ou que responde outra coisa. Vazia se nada falta."""
    try:
        perguntas = _perguntas(semente)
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
