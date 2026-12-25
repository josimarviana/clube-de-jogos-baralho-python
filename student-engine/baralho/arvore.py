"""arvore.py: árvore binária de busca para os jogos da mesa (aula 22), seus percursos e a remoção (aula 23)."""
from __future__ import annotations

from .ordenacao import chave_da_carta


class NoDaArvore:
    def __init__(self, valor) -> None:
        raise NotImplementedError("aula 22: escreva aqui")


class ArvoreDeBusca:
    """Aula 22. À esquerda, os menores; à direita, os maiores (pela key).

    raiz é o primeiro nó, ou None na árvore vazia. Cada NoDaArvore tem valor, esquerda e direita.
    inserir levanta ValueError se já existe um valor com a mesma chave, e a árvore não muda."""

    def __init__(self, key=chave_da_carta) -> None:
        raise NotImplementedError("aula 22: escreva aqui")

    def inserir(self, valor) -> None:
        raise NotImplementedError("aula 22: escreva aqui")

    def __contains__(self, valor) -> bool:
        raise NotImplementedError("aula 22: escreva aqui")

    def __len__(self) -> int:
        raise NotImplementedError("aula 22: escreva aqui")

    def antes(self, valor):
        """O valor de maior chave entre os menores que este, ou None. Ele não precisa estar na árvore."""
        raise NotImplementedError("aula 22: escreva aqui")

    def depois(self, valor):
        """O valor de menor chave entre os maiores que este, ou None. Ele não precisa estar na árvore."""
        raise NotImplementedError("aula 22: escreva aqui")

    def altura(self) -> int:
        """Árvore vazia tem altura 0; só a raiz, 1."""
        raise NotImplementedError("aula 22: escreva aqui")

    # ---------- aula 23 ----------
    def remover(self, valor) -> None:
        """Tira o valor. Quem não está levanta ValueError, e a árvore não muda.

        No lugar de um nó com dois filhos fica um vizinho dele na ordem: o de antes ou o de depois.
        A altura nunca aumenta."""
        raise NotImplementedError("aula 23: escreva aqui")

    def equilibrada(self) -> bool:
        """Em todo nó, as alturas dos dois lados diferem de no máximo 1. A árvore vazia é equilibrada."""
        raise NotImplementedError("aula 23: escreva aqui")

    def em_ordem(self) -> list:
        """Esquerda, raiz, direita: sai em ordem crescente."""
        raise NotImplementedError("aula 23: escreva aqui")

    def pre_ordem(self) -> list:
        """Raiz, esquerda, direita."""
        raise NotImplementedError("aula 23: escreva aqui")

    def pos_ordem(self) -> list:
        """Esquerda, direita, raiz."""
        raise NotImplementedError("aula 23: escreva aqui")
