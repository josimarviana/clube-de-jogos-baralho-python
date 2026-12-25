"""multiconjunto.py: dois baralhos e coringas, contando cópias (aula 24)."""
from __future__ import annotations

from collections import Counter

from contrato import Carta


class Multiconjunto:
    """Aula 24. Conjunto em que a mesma carta pode aparecer mais de uma vez, até um limite:
    `baralhos` cópias de cada carta e `coringas` coringas.

    len conta as cópias, e percorrer entrega cada cópia, em qualquer ordem."""

    def __init__(self, cartas=(), baralhos: int = 2, coringas: int = 4) -> None:
        raise NotImplementedError("aula 24: escreva aqui")

    def limite(self, carta: Carta) -> int:
        """Quantas cópias desta carta podem existir."""
        raise NotImplementedError("aula 24: escreva aqui")

    def adicionar(self, carta: Carta) -> None:
        """ValueError se a carta passaria do limite de cópias, e nada muda."""
        raise NotImplementedError("aula 24: escreva aqui")

    def remover(self, carta: Carta) -> None:
        """Tira uma cópia só. ValueError se não há nenhuma, e nada muda."""
        raise NotImplementedError("aula 24: escreva aqui")

    def contar(self, carta: Carta) -> int:
        """Quantas cópias há. A carta que não está vale 0, e perguntar não muda nada."""
        raise NotImplementedError("aula 24: escreva aqui")

    def faltam(self, alvo) -> list[Carta]:
        """As cartas de alvo que não estão aqui, contando as cópias. O multiconjunto não muda."""
        raise NotImplementedError("aula 24: escreva aqui")

    def fecha(self, alvo, maximo: int = 1) -> bool:
        """Dá para montar alvo com as cartas daqui, usando no máximo `maximo` coringas?
        Cada coringa paga uma carta que falta. ValueError se há coringa no alvo."""
        raise NotImplementedError("aula 24: escreva aqui")

    def __len__(self) -> int:
        raise NotImplementedError("aula 24: escreva aqui")

    def __iter__(self):
        raise NotImplementedError("aula 24: escreva aqui")

    def __contains__(self, carta: Carta) -> bool:
        raise NotImplementedError("aula 24: escreva aqui")
