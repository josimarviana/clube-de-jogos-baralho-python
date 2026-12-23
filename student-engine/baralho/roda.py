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


class IteradorDaRoda:
    """Aula 12. Uma volta pela roda circular, começando por quem tem a vez.

    Cada for pede um iterador novo à roda (iter), e o iterador guarda onde está e quantos faltam.
    """

    def __init__(self, primeiro: "No | None", quantos: int) -> None:
        raise NotImplementedError("aula 12: escreva aqui")

    def __iter__(self) -> "IteradorDaRoda":
        raise NotImplementedError("aula 12: escreva aqui")

    def __next__(self):
        raise NotImplementedError("aula 12: escreva aqui")


class RodaCircular:
    """Aula 12. Lista circular: o último aponta para o primeiro e a vez gira.

    _ultimo guarda o nó de quem joga por último na volta (None na roda vazia); quem tem a vez
    é o seguinte dele, _ultimo.proximo. inserir põe o novo no fim da volta, logo antes da vez.
    """

    def __init__(self, valores=()) -> None:
        raise NotImplementedError("aula 12: escreva aqui")

    def inserir(self, valor) -> None:
        """Põe no fim da volta, em O(1): entre o _ultimo e quem tem a vez."""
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

    def __iter__(self) -> IteradorDaRoda:
        """Uma volta, começando por quem tem a vez: um iterador novo a cada pedido."""
        raise NotImplementedError("aula 12: escreva aqui")

    def __len__(self) -> int:
        raise NotImplementedError("aula 12: escreva aqui")


class RodaDupla:
    """Aula 13. Lista circular dupla: cada nó conhece o próximo e o anterior, e a vez gira
    nos dois sentidos.

    _atual guarda o nó de quem tem a vez (None na roda vazia). horario diz o sentido em que a
    vez gira: True segue o proximo, False segue o anterior. inserir põe o novo no fim da volta,
    no sentido em que a roda gira, logo antes de quem tem a vez.
    """

    def __init__(self, valores=()) -> None:
        raise NotImplementedError("aula 13: escreva aqui")

    def inserir(self, valor) -> None:
        """Põe no fim da volta, em O(1): entre quem joga por último e quem tem a vez."""
        raise NotImplementedError("aula 13: escreva aqui")

    @property
    def atual(self):
        raise NotImplementedError("aula 13: escreva aqui")

    def avancar(self):
        """Passa a vez ao seguinte, no sentido em que a roda gira, e devolve quem ficou com ela."""
        raise NotImplementedError("aula 13: escreva aqui")

    def inverter(self) -> None:
        """Troca o sentido em que a vez gira, em O(1): nenhuma seta muda."""
        raise NotImplementedError("aula 13: escreva aqui")

    def remover(self, valor) -> None:
        """Tira alguém da roda. Se era a vez dele, a vez passa ao seguinte no sentido atual.

        RodaVazia se a roda está vazia; ValueError se o valor não está nela."""
        raise NotImplementedError("aula 13: escreva aqui")

    def __iter__(self):
        """Uma volta no sentido atual, começando por quem tem a vez."""
        raise NotImplementedError("aula 13: escreva aqui")

    def __len__(self) -> int:
        raise NotImplementedError("aula 13: escreva aqui")
