"""Catálogo do Baralho do Clube: 52 conceitos + coringa.

Cada carta: valor, naipe, conceito, titulo (só figuras), frase, codigo, linguagem, aula (livro 3) e icone.
Naipes: ♠ algoritmos, ♥ POO, ♣ estruturas de dados, ♦ engenharia de software.
"""

TEMAS = {
    "♠": "algoritmos",
    "♥": "orientação a objetos",
    "♣": "estruturas de dados",
    "♦": "engenharia de software",
}

# (valor, conceito, titulo da figura ou None, frase, codigo, linguagem, aula, icone)
CARTAS = {
    "♣": [
        ("A", "Lista", None, "a mão em ordem", 'mao = ["7♥", "K♠", "A♣"]', "python", 3, "lista"),
        ("2", "Tupla", None, "um par que não muda", 'carta = ("7", "♥")', "python", None, "tupla"),
        ("3", "Dicionário", None, "cada chave, um valor", 'pontos = {"A": 1, "J": 10}', "python", None, "dicionario"),
        ("4", "Conjunto", None, "sem carta repetida", 'vistas = {"7♥", "K♠"}', "python", None, "conjunto"),
        ("5", "Pilha", None, "o último a entrar sai primeiro", "pilha.append(carta)\ntopo = pilha.pop()", "python", 7, "pilha"),
        ("6", "Fila", None, "quem chega primeiro joga", "fila = deque(jogadores)\nvez = fila.popleft()", "python", 9, "fila"),
        ("7", "Deque", None, "entra e sai pelas duas pontas", "monte.appendleft(carta)\nmonte.pop()", "python", None, "deque"),
        ("8", "Lista ligada", None, "cada nó aponta o próximo", "no.prox = No(carta)", "python", 11, "ligada"),
        ("9", "Lista circular", None, "a vez volta ao primeiro", "atual = atual.prox", "python", 12, "circular"),
        ("10", "Multiconjunto", None, "conta as cartas repetidas", 'Counter(mao)["7♥"]', "python", 24, "multi"),
        ("J", "Árvore de busca", "Valete da Árvore", "menores à esquerda", "no = no.esq if chave < no.chave else no.dir", "python", 22, "arvore"),
        ("Q", "Tabela hash", "Dama do Hash", "acha sem procurar", "pos = hash(carta) % len(baldes)", "python", None, "hash"),
        ("K", "Heap", "Rei do Heap", "o melhor sempre no topo", "heapq.heappush(fila, (pontos, nome))", "python", 31, "heap"),
    ],
    "♠": [
        ("A", "Laço", None, "carta por carta", "for carta in mao:\n    print(carta)", "python", 1, "laco"),
        ("2", "Condição", None, "se estourou, perdeu", "if pontos > 21:\n    estourou = True", "python", None, "condicao"),
        ("3", "Função", None, "dá um nome à jogada", "def soma(mao):\n    return sum(mao)", "python", None, "funcao"),
        ("4", "Busca linear", None, "olha uma por uma", 'achou = "7♥" in mao', "python", None, "linear"),
        ("5", "Custo O(n)", None, "dobra a mão, dobra o tempo", "passos = sum(1 for _ in mao)  # O(n)", "python", 5, "custo"),
        ("6", "Inserção", None, "como quem arruma a mão", "while i > 0 and v[i-1] > x:\n    v[i] = v[i-1]; i -= 1", "python", 14, "insercao"),
        ("7", "Busca binária", None, "corta a mesa ao meio", "meio = (ini + fim) // 2", "python", 16, "binaria"),
        ("8", "Recursão", None, "um problema dentro do outro", "def conta(n):\n    return 0 if n == 0 else 1 + conta(n - 1)", "python", 19, "recursao"),
        ("9", "Merge sort", None, "divide, ordena e junta", "return junta(ordena(esq), ordena(dir))", "python", 15, "merge"),
        ("10", "Backtracking", None, "tenta, volta e tenta de novo", "mao.append(c); tenta(); mao.pop()", "python", 18, "backtracking"),
        ("J", "Memoização", "Valete da Memoização", "não conta duas vezes", "@cache\ndef combos(n):\n    return n", "python", 21, "memo"),
        ("Q", "Quicksort", "Dama do Quicksort", "escolhe o pivô e separa", "pivo = v[len(v) // 2]", "python", 15, "quick"),
        ("K", "Monte Carlo", "Rei do Monte Carlo", "mil partidas no sorteio", "amostra = random.sample(baralho, 5)", "python", 32, "dados"),
    ],
    "♥": [
        ("A", "Objeto", None, "uma carta de verdade", 'carta = Carta("A", Naipe.ESPADAS)', "python", None, "objeto"),
        ("2", "Atributo", None, "o que o objeto tem", 'carta.valor  # "A"', "python", None, "atributo"),
        ("3", "Método", None, "o que o objeto faz", "topo = baralho.comprar()", "python", 4, "metodo"),
        ("4", "Construtor", None, "monta o objeto", "def __init__(self, semente):\n    self.semente = semente", "python", 4, "construtor"),
        ("5", "Encapsulamento", None, "o que é da carta fica nela", "self._cartas = []", "python", 7, "capsula"),
        ("6", "Propriedade", None, "lê sem mexer por dentro", "@property\ndef topo(self):\n    return self._cartas[-1]", "python", None, "chave"),
        ("7", "Dataclass", None, "classe sem burocracia", "@dataclass(frozen=True)\nclass Carta:\n    valor: str", "python", None, "dataclass"),
        ("8", "Enum", None, "só existem quatro naipes", 'class Naipe(Enum):\n    COPAS = "♥"', "python", None, "enum"),
        ("9", "Herança", None, "o filho aproveita o pai", "class Truco(MotorBase):\n    pass", "python", None, "heranca"),
        ("10", "Polimorfismo", None, "mesma ordem, jogos diferentes", "for motor in (truco, escopa):\n    motor.jogadas_legais()", "python", None, "poli"),
        ("J", "Exceção", "Valete da Exceção", "quando o monte acaba", 'raise PilhaVazia("monte vazio")', "python", 7, "excecao"),
        ("Q", "Protocolo", "Dama do Protocolo", "o que todo jogador sabe fazer", "class Jogador(Protocol):\n    def escolher(self, visao, jogadas): ...", "python", None, "tomada"),
        ("K", "Classe", "Rei da Classe", "a fôrma de todas as cartas", "class Baralho:\n    def comprar(self): ...", "python", None, "classe"),
    ],
    "♦": [
        ("A", "Teste", None, "prova que funciona", "def test_pilha_nova():\n    assert len(Pilha()) == 0", "python", None, "teste"),
        ("2", "Caso de limite", None, "e se a mão estiver vazia?", "assert soma([]) == 0", "python", 1, "limite"),
        ("3", "Caso inválido", None, "carta 11 não existe", 'with pytest.raises(ValueError):\n    Carta("11", Naipe.COPAS)', "python", 2, "invalido"),
        ("4", "Docstring", None, "o código se explica", '"""Compra a carta do topo."""', "python", None, "doc"),
        ("5", "Type hints", None, "diz o tipo de cada coisa", "def soma(mao: list[Carta]) -> int:\n    return len(mao)", "python", None, "tipos"),
        ("6", "Semente fixa", None, "o mesmo sorteio sempre", "rng = random.Random(42)", "python", 4, "semente"),
        ("7", "Medir", None, "cronometre antes de opinar", "timeit(lambda: len(mao), number=1000)", "python", 7, "cronometro"),
        ("8", "Branch", None, "um caminho para cada ideia", "git switch -c aula-07", "git", None, "branch"),
        ("9", "Refatorar", None, "mesmo jogo, código melhor", 'regras = REGRAS["mineiro"]', "python", None, "refatorar"),
        ("10", "Integração contínua", None, "testa a cada push", "on: [push, pull_request]", "yaml", None, "ci"),
        ("J", "Commit", "Valete do Commit", "salva a jogada", 'git commit -m "pilha da paciência"', "git", None, "commit"),
        ("Q", "Depuração", "Dama do Debug", "pausa e olha por dentro", "breakpoint()", "python", None, "debug"),
        ("K", "Versão", "Rei da Versão", "o jogo pronto, com nome", "git tag v1.0", "git", None, "versao"),
    ],
}

CORINGA = ("*", "Coringa", None, "o bug que vale qualquer carta", "None", "python", None, "bug")

ORDEM_NAIPES = ("♣", "♥", "♠", "♦")  # a mesma ordem do enum Naipe do contrato


def dificuldade(valor: str) -> int:
    """1 = básico (A a 4), 2 = intermediário (5 a 8), 3 = avançado (9 a K)."""
    ordem = ("A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K")
    i = ordem.index(valor)
    return 1 if i <= 3 else 2 if i <= 7 else 3
