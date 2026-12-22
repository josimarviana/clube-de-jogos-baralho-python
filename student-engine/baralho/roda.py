"""roda.py: a roda dos jogadores como lista encadeada (aula 11), circular (aula 12)
e dupla, com sentido que se inverte (aula 13)."""
from __future__ import annotations


class RodaVazia(IndexError):
    """Pedir a vez numa roda sem ninguém."""


class No:
    """Um nó da lista: o valor e o próximo (e o anterior, na lista dupla)."""

    def __init__(self, valor, proximo: "No | None" = None, anterior: "No | None" = None) -> None:
        raise NotImplementedError("aula 11: escreva aqui")


class Roda:
    """Aula 11. Lista simplesmente encadeada: inserir no fim, percorrer, remover.

    inicio guarda o primeiro nó e _fim o último (None na roda vazia); _tamanho conta os nós.
    """

    def __init__(self) -> None:
        raise NotImplementedError("aula 11: escreva aqui")

    def inserir(self, valor) -> None:
        """Põe no fim da roda, em O(1): o _fim diz onde ligar o nó novo."""
        raise NotImplementedError("aula 11: escreva aqui")

    def remover(self, valor) -> None:
        """Tira o primeiro nó com o valor, ligando o anterior ao seguinte.

        ValueError se o valor não está na roda."""
        raise NotImplementedError("aula 11: escreva aqui")

    def __iter__(self):
        raise NotImplementedError("aula 11: escreva aqui")

    def __len__(self) -> int:
        raise NotImplementedError("aula 11: escreva aqui")

    def __contains__(self, valor) -> bool:
        raise NotImplementedError("aula 11: escreva aqui")


class RodaCircular:
    """Aula 12. Lista circular: o último aponta para o primeiro e a vez gira.

    atual é quem tem a vez; inserir põe o novo logo antes de atual (no fim da volta).
    """

    def __init__(self, valores=()) -> None:
        raise NotImplementedError("aula 12: escreva aqui")

    def inserir(self, valor) -> None:
        raise NotImplementedError("aula 12: escreva aqui")

    @property
    def atual(self):
        raise NotImplementedError("aula 12: escreva aqui")

    def avancar(self):
        """Passa a vez para o próximo e devolve quem ficou com ela."""
        raise NotImplementedError("aula 12: escreva aqui")

    def remover(self, valor) -> None:
        """Tira alguém da roda. Se era a vez dele, a vez passa ao próximo.

        RodaVazia se a roda está vazia; ValueError se o valor não está nela."""
        raise NotImplementedError("aula 12: escreva aqui")

    def __iter__(self):
        """Uma volta, começando por quem tem a vez."""
        raise NotImplementedError("aula 12: escreva aqui")

    def __len__(self) -> int:
        raise NotImplementedError("aula 12: escreva aqui")


class RodaDupla(RodaCircular):
    """Aula 13. Lista circular dupla: cada nó conhece o próximo e o anterior,
    e a roda pode girar nos dois sentidos (inverter)."""

    def __init__(self, valores=()) -> None:
        raise NotImplementedError("aula 13: escreva aqui")

    def inserir(self, valor) -> None:
        raise NotImplementedError("aula 13: escreva aqui")

    def avancar(self):
        raise NotImplementedError("aula 13: escreva aqui")

    def inverter(self) -> None:
        """Troca o sentido em que a vez gira."""
        raise NotImplementedError("aula 13: escreva aqui")

    def remover(self, valor) -> None:
        raise NotImplementedError("aula 13: escreva aqui")

    def __iter__(self):
        raise NotImplementedError("aula 13: escreva aqui")
