"""multiconjunto.py: dois baralhos e coringas, contando cópias (aula 24)."""
from __future__ import annotations

from collections import Counter

from contrato import Carta


class Multiconjunto:
    """Aula 24. Conjunto em que a mesma carta pode aparecer mais de uma vez, até um limite:
    `baralhos` cópias de cada carta e `coringas` coringas."""

    def __init__(self, cartas=(), baralhos: int = 2, coringas: int = 4) -> None:
        raise NotImplementedError("aula 24: escreva aqui")

    def limite(self, carta: Carta) -> int:
        raise NotImplementedError("aula 24: escreva aqui")

    def adicionar(self, carta: Carta) -> None:
        """ValueError se a carta passaria do limite de cópias."""
        raise NotImplementedError("aula 24: escreva aqui")

    def remover(self, carta: Carta) -> None:
        """ValueError se não há cópia da carta."""
        raise NotImplementedError("aula 24: escreva aqui")

    def contar(self, carta: Carta) -> int:
        raise NotImplementedError("aula 24: escreva aqui")

    def __len__(self) -> int:
        raise NotImplementedError("aula 24: escreva aqui")

    def __iter__(self):
        raise NotImplementedError("aula 24: escreva aqui")

    def __contains__(self, carta: Carta) -> bool:
        raise NotImplementedError("aula 24: escreva aqui")
