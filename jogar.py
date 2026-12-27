#!/usr/bin/env python3
"""jogar.py: a mesa no terminal (pronto, vem com o livro). Precisa da sua mesa.py, da aula 32.

  python3 jogar.py                      a lista de jogos
  python3 jogar.py burro                você contra a máquina
  python3 jogar.py truco -r paulista -s 7 -p 4    regra, semente e quantas pessoas
  python3 jogar.py --noite              a máquina joga todos, e o telão dá os resultados

Na sua vez, digite o número da jogada; "?" pede um palpite; "s" sai.
Os jogos da máquina são sorteados: ela conhece as regras e nada mais.
"""
import argparse
import os
import random
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
MOTOR = Path(os.environ.get("MOTOR", RAIZ / "student-engine")).resolve()
sys.path[:0] = [str(MOTOR), str(RAIZ / "contracts")]

from baralho.mesa import JOGOS, Sorteado, abrir, conduzir, mostrar, palpites, resultado  # noqa: E402

NOMES = {"banca": "a banca", 0: "você", **{j: f"máquina {j}" for j in range(1, 9)}}


class Saiu(Exception):
    pass


class Pessoa:
    """O Jogador que pergunta no teclado. Só o palpite usa a partida, e ele não espia."""

    def __init__(self, partida, rng):
        self.partida, self.rng = partida, rng

    def escolher(self, visao, jogadas):
        print("\n" + mostrar(visao, NOMES))
        extras = ", ".join(f"{k} {v}" for k, v in visao.extras.items() if v not in ("", (), None))
        print("placar:", visao.placar, extras)
        for i, jogada in enumerate(jogadas, 1):
            print(f"  {i:2}  {jogada}")
        while True:
            try:
                texto = input("sua jogada: ").strip().lower()
            except EOFError:
                raise Saiu from None
            if texto == "s":
                raise Saiu
            if texto == "?":
                chance, jogada = palpites(self.partida, self.rng, 20)[0]
                print(f"  palpite: {jogada} ({chance:.0%} em 20 sorteios)")
            elif texto.isdecimal() and 1 <= int(texto) <= len(jogadas):
                return jogadas[int(texto) - 1]
            else:
                print(f"  digite um número de 1 a {len(jogadas)}, ? ou s")


def contar(jogada, partida):
    if jogada.jogador != 0:
        print(f"{NOMES[jogada.jogador]}: {jogada}")


def noite(semente, limite=2000):
    for nome in JOGOS:
        partida = abrir(nome, semente)
        rng = random.Random(semente)
        fim = conduzir(partida, {j: Sorteado(rng) for j in partida.jogadores()}, limite)
        cadeiras = {"banca": "a banca", **{j: f"cadeira {j}" for j in partida.jogadores()}}
        print(f"{nome:10} {len(partida.historico):5} jogadas  {resultado(fim, cadeiras)}")


def main():
    p = argparse.ArgumentParser(description="A mesa do Clube no terminal.")
    p.add_argument("jogo", nargs="?")
    p.add_argument("-r", "--regra", default="padrao")
    p.add_argument("-s", "--semente", type=int)
    p.add_argument("-p", "--pessoas", type=int)
    p.add_argument("--noite", action="store_true")
    a = p.parse_args()
    semente = random.randrange(10_000) if a.semente is None else a.semente
    if a.noite:
        return noite(semente)
    if a.jogo is None:
        for nome, (_, regras) in JOGOS.items():
            print(f"{nome:10} regras: {', '.join(regras)}")
        return None
    try:
        partida = abrir(a.jogo, semente, a.regra, a.pessoas)
    except ValueError as erro:
        sys.exit(str(erro))
    print(f"semente {semente}")
    rng = random.Random(semente)
    jogadores = {j: Sorteado(rng) for j in partida.jogadores()}
    jogadores[0] = Pessoa(partida, rng)
    try:
        fim = conduzir(partida, jogadores, ao_jogar=contar)
    except (Saiu, KeyboardInterrupt):
        print("\naté a próxima")
        return None
    print("\n" + mostrar(partida.visao(0), NOMES))
    print(resultado(fim, NOMES))
    return None


if __name__ == "__main__":
    main()
