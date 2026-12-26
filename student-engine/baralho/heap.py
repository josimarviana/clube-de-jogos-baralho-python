"""heap.py: a fila de prioridade da Mesa, um heap de máximo guardado numa lista (aula 30)."""
from __future__ import annotations


class HeapVazio(IndexError):
    """Olhar o topo ou tirar de um heap sem nada."""


class Heap:
    """Aula 30. Quem tem a maior prioridade fica no topo, e sai primeiro. No empate, sai antes
    quem chegou antes. As prioridades precisam se comparar entre si; os valores, não.

    Os testes olham `itens`: uma lista de tuplas que começam pela prioridade e terminam no valor.
    O pai da posição i é (i - 1) // 2; os filhos, 2 * i + 1 e 2 * i + 2. Nenhum filho ganha do pai."""

    def __init__(self) -> None:
        raise NotImplementedError("aula 30: escreva aqui")

    def __len__(self) -> int:
        """Quantos estão no heap."""
        raise NotImplementedError("aula 30: escreva aqui")

    def inserir(self, prioridade, valor) -> None:
        """Entra no fim da lista e sobe enquanto ganha do pai: O(log n)."""
        raise NotImplementedError("aula 30: escreva aqui")

    def topo(self):
        """O valor de maior prioridade, sem tirar: O(1). HeapVazio se não há ninguém."""
        raise NotImplementedError("aula 30: escreva aqui")

    def tirar(self):
        """Tira e devolve o valor do topo: O(log n). HeapVazio se não há ninguém.
        O último da lista vai para o topo e desce, trocando com o filho que ganha do outro."""
        raise NotImplementedError("aula 30: escreva aqui")


