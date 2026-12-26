"""tabela.py: uma tabela hash feita à mão, para ver como o dicionário acha sem procurar (aula 29)."""
from __future__ import annotations


class TabelaHash:
    """Aula 29. Liga cada chave a um valor, como o dict.

    `gavetas` é uma lista de listas de pares (chave, valor). O hash da chave diz em que gaveta
    olhar, e o == diz qual dos pares é o dela. Quando há mais pares que gavetas, as gavetas
    dobram e os pares são distribuídos de novo. Aqui dentro não vale usar dict nem set."""

    def __init__(self, quantas: int = 8) -> None:
        """Começa com `quantas` gavetas vazias. ValueError se for menos de uma."""
        raise NotImplementedError("aula 29: escreva aqui")

    def posicao(self, chave) -> int:
        """O número da gaveta desta chave, de 0 a len(gavetas) - 1.
        A chave que não tem hash (lista, por exemplo) dá TypeError."""
        raise NotImplementedError("aula 29: escreva aqui")

    def guardar(self, chave, valor) -> None:
        """Se a chave já está, troca o valor. Se não está, entra um par novo."""
        raise NotImplementedError("aula 29: escreva aqui")

    def buscar(self, chave, padrao=None):
        """O valor da chave, ou `padrao` se ela não está. Buscar não muda a tabela."""
        raise NotImplementedError("aula 29: escreva aqui")

    def tirar(self, chave):
        """Tira o par e devolve o valor. KeyError se a chave não está."""
        raise NotImplementedError("aula 29: escreva aqui")

    def __contains__(self, chave) -> bool:
        raise NotImplementedError("aula 29: escreva aqui")

    def __len__(self) -> int:
        raise NotImplementedError("aula 29: escreva aqui")

    def __iter__(self):
        """As chaves, em qualquer ordem."""
        raise NotImplementedError("aula 29: escreva aqui")
