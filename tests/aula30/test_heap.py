"""Aula 30. O heap: o topo, a regra do pai, a ordem de saída e o custo."""
import random

import pytest

from baralho.heap import Heap, HeapVazio

NOTAS = [3, 9, 4, 7, 1, 8, 2, 6, 5]


class Contada:
    """Uma prioridade que conta quantas vezes foi comparada."""
    comparacoes = 0

    def __init__(self, n):
        self.n = n

    def _conta(self, outra, resposta):
        Contada.comparacoes += 1
        return resposta

    def __eq__(self, outra):
        return self._conta(outra, self.n == outra.n)

    def __lt__(self, outra):
        return self._conta(outra, self.n < outra.n)

    def __gt__(self, outra):
        return self._conta(outra, self.n > outra.n)

    def __le__(self, outra):
        return self._conta(outra, self.n <= outra.n)

    def __ge__(self, outra):
        return self._conta(outra, self.n >= outra.n)


class SemOrdem:
    """Um valor que não aceita < nem >, como a Carta."""


def encher(prioridades):
    heap = Heap()
    for p in prioridades:
        heap.inserir(p, f"v{p}")
    return heap


def conferir(heap):
    """Nenhum filho ganha do pai."""
    p = [item[0] for item in heap.itens]
    for i in range(1, len(p)):
        assert p[(i - 1) // 2] >= p[i], f"a posição {i} ganha do pai: {p}"


def test_o_maior_no_topo():
    assert encher(NOTAS).topo() == "v9"


def test_olhar_o_topo_nao_tira():
    heap = encher(NOTAS)
    assert heap.topo() == heap.topo() == "v9" and len(heap) == 9


def test_o_topo_muda_quando_chega_alguem_melhor():
    heap, topos = Heap(), []
    for p in NOTAS:
        heap.inserir(p, p)
        topos.append(heap.topo())
    assert topos == [3, 9, 9, 9, 9, 9, 9, 9, 9]


def test_sai_do_maior_para_o_menor():
    heap = encher(NOTAS)
    assert [heap.tirar() for _ in NOTAS] == [f"v{p}" for p in range(9, 0, -1)]
    assert len(heap) == 0


def test_depois_do_topo_vem_o_segundo():
    heap = encher(NOTAS)
    assert (heap.tirar(), heap.topo(), len(heap)) == ("v9", "v8", 8)


def test_os_itens_guardam_a_prioridade_e_o_valor():
    heap = encher([3, 9])
    assert [(item[0], item[-1]) for item in heap.itens] == [(9, "v9"), (3, "v3")]


@pytest.mark.parametrize("chegada", [range(20), range(20, 0, -1), NOTAS, [5] * 10, [1, 2] * 6])
def test_nenhum_filho_ganha_do_pai(chegada):
    heap = Heap()
    for p in chegada:
        heap.inserir(p, p)
        conferir(heap)
    while len(heap):
        heap.tirar()
        conferir(heap)


def test_no_empate_sai_quem_chegou_antes():
    heap = Heap()
    for nome in ["Ana", "Bruno", "Carla", "professor"]:
        heap.inserir(7, nome)
    heap.inserir(8, "visita")
    assert [heap.tirar() for _ in range(5)] == ["visita", "Ana", "Bruno", "Carla", "professor"]


def test_a_chegada_vale_mesmo_depois_de_alguem_sair():
    heap = Heap()
    for nome in ["Ana", "Bruno", "Carla"]:
        heap.inserir(7, nome)
    assert heap.tirar() == "Ana"
    heap.inserir(7, "professor")
    assert [heap.tirar() for _ in range(3)] == ["Bruno", "Carla", "professor"]


def test_os_valores_nao_precisam_ter_ordem():
    a, b = SemOrdem(), SemOrdem()
    heap = Heap()
    heap.inserir(7, a)
    heap.inserir(7, b)
    assert heap.tirar() is a and heap.tirar() is b


def test_a_prioridade_pode_ser_uma_tupla():
    heap = Heap()
    for nota in [(1, 14, 12), (6, 7, 2), (2, 9, 4, 13)]:
        heap.inserir(nota, nota[0])
    assert [heap.tirar() for _ in range(3)] == [6, 2, 1]


def test_o_valor_pode_ser_none():
    heap = Heap()
    heap.inserir(1, None)
    assert heap.topo() is None and heap.tirar() is None and len(heap) == 0


def test_um_so_e_volta_a_encher():
    heap = encher([5])
    assert heap.tirar() == "v5" and len(heap) == 0
    heap.inserir(2, "de novo")
    assert heap.topo() == "de novo"


def test_dois_heaps_nao_dividem_a_lista():
    a, b = encher([1]), Heap()
    assert len(a) == 1 and len(b) == 0


def test_heap_vazio():
    heap = Heap()
    assert len(heap) == 0
    with pytest.raises(HeapVazio):
        heap.topo()
    with pytest.raises(HeapVazio):
        heap.tirar()
    with pytest.raises(IndexError):
        heap.tirar()


@pytest.mark.parametrize("semente", range(5))
def test_entradas_e_saidas_misturadas(semente):
    rng = random.Random(semente)
    heap, lista = Heap(), []
    for chegada in range(600):
        if lista and rng.random() < 0.45:
            certo = max(lista)
            lista.remove(certo)
            assert heap.tirar() == certo
        else:
            item = (rng.randrange(40), -chegada)
            heap.inserir(item[0], item)
            lista.append(item)
        conferir(heap)
        assert len(heap) == len(lista)


@pytest.mark.parametrize("chegada", ["sobe", "desce", "sorteada"])
def test_cada_operacao_anda_um_caminho_so(chegada):
    numeros = list(range(1023))
    if chegada == "desce":
        numeros.reverse()
    elif chegada == "sorteada":
        random.Random(30).shuffle(numeros)
    heap = Heap()
    for n in numeros:
        Contada.comparacoes = 0
        heap.inserir(Contada(n), n)
        assert Contada.comparacoes <= 30          # no máximo 10 pais
    for _ in numeros:
        Contada.comparacoes = 0
        heap.tirar()
        assert Contada.comparacoes <= 60          # no máximo 10 andares, dois filhos em cada um
