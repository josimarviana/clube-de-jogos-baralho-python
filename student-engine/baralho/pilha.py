"""pilha.py: a pilha da Paciência com lista (aula 07) e com nós (aula 09)."""
from __future__ import annotations


class PilhaVazia(Exception):
    """Tirar ou olhar o topo de uma pilha sem cartas."""


class Pilha:
    """Aula 07. O topo é o fim da lista: empilhar e desempilhar custam O(1)."""

    def __init__(self) -> None:
        raise NotImplementedError("aula 07: escreva aqui")

    def empilhar(self, item) -> None:
        raise NotImplementedError("aula 07: escreva aqui")

    def desempilhar(self):
        raise NotImplementedError("aula 07: escreva aqui")

    def topo(self):
        raise NotImplementedError("aula 07: escreva aqui")

    def vazia(self) -> bool:
        raise NotImplementedError("aula 07: escreva aqui")

    def __len__(self) -> int:
        raise NotImplementedError("aula 07: escreva aqui")


# ---------- aula 09 ----------

class No:
    """Aula 09. Um nó da pilha: a carta e o nó de baixo (None no fundo)."""

    def __init__(self, valor, proximo: "No | None" = None) -> None:
        raise NotImplementedError("aula 09: escreva aqui")


class PilhaEncadeada:
    """Aula 09. A mesma pilha, sem lista: o topo é o primeiro nó, e cada nó aponta para o de baixo.

    _topo guarda o nó do topo (None na pilha vazia) e _tamanho conta os nós.
    """

    def __init__(self) -> None:
        raise NotImplementedError("aula 09: escreva aqui")

    def empilhar(self, item) -> None:
        raise NotImplementedError("aula 09: escreva aqui")

    def desempilhar(self):
        raise NotImplementedError("aula 09: escreva aqui")

    def topo(self):
        raise NotImplementedError("aula 09: escreva aqui")

    def vazia(self) -> bool:
        raise NotImplementedError("aula 09: escreva aqui")

    def __len__(self) -> int:
        raise NotImplementedError("aula 09: escreva aqui")

    def cartas(self) -> list:
        """As cartas do topo para o fundo, percorrendo os nós, sem mexer na pilha."""
        raise NotImplementedError("aula 09: escreva aqui")
