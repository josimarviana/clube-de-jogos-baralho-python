"""pilha.py: a pilha da Paciência (aula 07)."""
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
