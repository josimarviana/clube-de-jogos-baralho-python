"""Confere os trechos de código das 53 cartas: Python executa, git roda num repositório de teste, YAML lê."""
import ast
import os
import subprocess
import sys
import tempfile

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dados import CARTAS, CORINGA  # noqa: E402

PREAMBULO = r'''
import random, heapq, pytest
from collections import deque, Counter
from dataclasses import dataclass
from enum import Enum
from functools import cache
from typing import Protocol
from timeit import timeit

class Naipe(Enum):
    PAUS = "♣"; COPAS = "♥"; ESPADAS = "♠"; OUROS = "♦"

VALORES = ("A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K")

@dataclass(frozen=True)
class Carta:
    valor: str
    naipe: Naipe | None = None
    def __post_init__(self):
        if self.valor not in VALORES or self.naipe is None:
            raise ValueError("carta inválida")

class PilhaVazia(IndexError): pass
class Pilha:
    def __init__(self): self._c = []
    def __len__(self): return len(self._c)
class Baralho:
    def __init__(self): self._c = [Carta(v, Naipe.COPAS) for v in VALORES]
    def comprar(self): return self._c.pop()
class MotorBase: pass
class _Motor:
    def jogadas_legais(self): return []
class No:
    def __init__(self, v): self.v = v; self.chave = 5; self.prox = self; self.esq = self.dir = None
def soma(mao): return len(mao)
def junta(a, b): return sorted(a + b)
def ordena(v): return sorted(v)
def tenta(): pass

mao = ["7♥", "K♠", "A♣"]
pilha = ["A♣", "2♣"]; carta = "3♣"
jogadores = [0, 1, 2, 3]
monte = deque(["A♣", "2♣"])
no = No("7♥"); atual = no; v = 5
baldes = [[] for _ in range(8)]
fila = []
pontos = 22; nome = "Ana"
baralho = [f"{x}{n.value}" for n in Naipe for x in VALORES]
c = "7♥"
ini, fim = 0, 9
i, x = 3, 1
v = [5, 7, 9, 2]
esq, dir = [3, 1], [2]
truco, escopa = _Motor(), _Motor()
chave = 3
REGRAS = {"mineiro": object()}
self = type("S", (), {})()
'''


CONTEXTO = {  # o que cada trecho supõe que já existe
    "Atributo": 'carta = Carta("A", Naipe.ESPADAS)',
    "Método": "baralho = Baralho()",
}


def py(codigo: str, conceito: str = "") -> str:
    ns: dict = {}
    exec(PREAMBULO, ns)
    exec(CONTEXTO.get(conceito, ""), ns)
    alvo = codigo
    arvore = ast.parse(codigo) if "return" not in codigo.split("\n")[0] else None
    if arvore is None:  # return solto: vira corpo de função
        alvo = "def _f():\n" + "\n".join("    " + l for l in codigo.split("\n")) + "\n_f()"
    compile(alvo, "<carta>", "exec")
    if "breakpoint()" in codigo:
        return "compila (não executa: abriria o depurador)"
    if codigo.startswith("raise "):
        try:
            exec(alvo, ns)
        except Exception as e:  # o raise é o próprio exemplo
            return f"executa (levanta {type(e).__name__})"
        raise AssertionError("raise não levantou")
    exec(alvo, ns)
    return "executa"


def git(codigo: str, repo: str) -> str:
    r = subprocess.run(codigo, shell=True, cwd=repo, capture_output=True, text=True)
    if r.returncode:
        raise AssertionError(r.stderr)
    return "roda"


def main() -> int:
    repo = tempfile.mkdtemp()
    for cmd in ("git init -q", "git config user.email a@b.c", "git config user.name Clube",
                "touch pilha.py", "git add pilha.py"):
        subprocess.run(cmd, shell=True, cwd=repo, check=True)
    todas = [(n, c) for n, cs in CARTAS.items() for c in cs] + [("", CORINGA)]
    # ordem dos comandos git: branch, commit, tag
    todas.sort(key=lambda t: {"branch": 0, "commit": 1, "versao": 2}.get(t[1][7], -1))
    erros = 0
    for naipe, (valor, conceito, _t, _f, codigo, ling, _a, _i) in todas:
        try:
            if ling == "python":
                res = py(codigo, conceito)
            elif ling == "git":
                res = git(codigo, repo)
            else:
                assert yaml.safe_load(codigo) is not None
                res = "lê"
            print(f"ok   {valor}{naipe:<2} {conceito:<20} {res}")
        except Exception as e:  # noqa: BLE001
            erros += 1
            print(f"ERRO {valor}{naipe:<2} {conceito:<20} {type(e).__name__}: {e}")
    print(f"\n{len(todas) - erros} de {len(todas)} trechos conferidos")
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
