"""Ícones das cartas, num quadro de 100 x 100. Cada função recebe a cor do naipe."""
from texto import texto

Y, P, K, W = "#ffc93c", "#ff6b5b", "#1b1d2a", "#ffffff"


def R(x, y, w, h, f, rx=3, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{f}" {extra}/>'


def C(x, y, r, f, extra=""):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" {extra}/>'


def L(d, cor=K, w=5, extra=""):
    return f'<path d="{d}" stroke="{cor}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def F(d, f):
    return f'<path d="{d}" fill="{f}"/>'


def T(txt, tam, x, y, cor=K, fonte="JetBrainsMono-Bold"):
    return texto(txt, fonte, tam, x, y, cor)[0]


def seta(x1, y1, x2, y2, cor=K, w=4.5):
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    h = 7
    p1 = (x2 - h * math.cos(a - 0.6), y2 - h * math.sin(a - 0.6))
    p2 = (x2 - h * math.cos(a + 0.6), y2 - h * math.sin(a + 0.6))
    return L(f"M{x1} {y1}L{x2} {y2}M{p1[0]:.1f} {p1[1]:.1f}L{x2} {y2}L{p2[0]:.1f} {p2[1]:.1f}", cor, w)


def cartinha(x, y, f, w=20, h=28, rot=0):
    t = f'transform="rotate({rot} {x + w / 2} {y + h / 2})"' if rot else ""
    return R(x, y, w, h, f, 3, t)


# formas dos naipes, num quadro 100 x 100
NAIPE = {
    "♥": "M50 90C22 70 4 54 4 32C4 15 16 5 30 5C40 5 47 11 50 19C53 11 60 5 70 5C84 5 96 15 96 32C96 54 78 70 50 90Z",
    "♦": "M50 3C60 20 75 37 92 50C75 63 60 80 50 97C40 80 25 63 8 50C25 37 40 20 50 3Z",
    "♠": "M50 3C64 24 96 40 96 63C96 77 86 85 74 85C65 85 58 81 54 74C55 84 59 91 67 96H33C41 91 45 84 46 74C42 81 35 85 26 85C14 85 4 77 4 63C4 40 36 24 50 3Z",
    "♣": "M50 3A21 21 0 0 1 66.5 37A21 21 0 1 1 55 72C56 84 59 91 67 96H33C41 91 44 84 45 72A21 21 0 1 1 33.5 37A21 21 0 0 1 50 3Z",
}


def naipe(n, x, y, tam, cor):
    s = tam / 100
    return f'<path d="{NAIPE[n]}" fill="{cor}" transform="translate({x - tam / 2:.1f} {y - tam / 2:.1f}) scale({s:.3f})"/>'


I = {}


def icone(nome):
    def reg(f):
        I[nome] = f
        return f
    return reg


# ♣ estruturas de dados -------------------------------------------------------
@icone("lista")
def _(c):
    s = L("M10 26H4V74H10M90 26H96V74H90", K, 5)
    for i, f in enumerate([c, Y, c, P]):
        s += cartinha(12 + i * 19.5, 32, f, 16, 36)
    return s + "".join(C(20 + i * 19.5, 84, 3, K) for i in range(4))


@icone("tupla")
def _(c):
    s = L("M20 16C6 34 6 66 20 84M80 16C94 34 94 66 80 84", K, 6)
    s += cartinha(26, 30, c, 22, 40) + cartinha(52, 30, Y, 22, 40)
    s += R(40, 74, 20, 16, K, 3) + L("M44 74V68A6 6 0 0 1 56 68V74", K, 4)
    return s


@icone("dicionario")
def _(c):
    s = ""
    for i, (a, b) in enumerate([(c, Y), (c, P), (c, Y)]):
        y = 14 + i * 26
        s += R(8, y, 28, 18, a, 4) + seta(42, y + 9, 58, y + 9) + R(64, y, 28, 18, b, 4)
    return s


@icone("conjunto")
def _(c):
    s = C(50, 50, 44, "none", f'stroke="{K}" stroke-width="5"')
    s += C(34, 38, 10, c) + R(54, 26, 20, 20, Y, 4) + F("M30 76L42 56L54 76Z", P) + naipe("♥", 68, 66, 20, c)
    return s


@icone("pilha")
def _(c):
    s = L("M50 4V18M42 11L50 19L58 11", K, 5)
    for i, f in enumerate([c, Y, c, P, c]):
        s += R(16 + (i % 2) * 4, 84 - i * 14, 64, 12, f, 3)
    return s


@icone("fila")
def _(c):
    s = ""
    for i, f in enumerate([c, c, Y, c]):
        s += cartinha(10 + i * 18, 32, f, 14, 34)
    s += seta(84, 49, 98, 49) + seta(2, 80, 16, 80, K, 4) + L("M16 80H50", K, 4, 'stroke-dasharray="2 7"')
    return s


@icone("deque")
def _(c):
    s = ""
    for i, f in enumerate([Y, c, c, P]):
        s += cartinha(22 + i * 15, 30, f, 12, 40)
    s += seta(16, 38, 2, 38) + seta(2, 62, 16, 62) + seta(84, 38, 98, 38) + seta(98, 62, 84, 62)
    return s


def no(x, y, f):
    return R(x, y, 24, 20, f, 4) + R(x + 24, y, 10, 20, K, 2) + C(x + 29, y + 10, 2.5, W)


@icone("ligada")
def _(c):
    s = no(2, 22, c) + seta(36, 32, 48, 32) + no(50, 22, Y)
    s += L("M86 42V56H16V64", K, 4.5) + seta(16, 60, 16, 66) + no(10, 66, P) + L("M44 76H58", K, 4.5) + R(60, 70, 14, 12, "none", 2, f'stroke="{K}" stroke-width="3"')
    return s


@icone("circular")
def _(c):
    import math
    s = C(50, 50, 32, "none", f'stroke="{K}" stroke-width="4" stroke-dasharray="6 6"')
    for i, f in enumerate([c, Y, c, P]):
        a = math.radians(-90 + i * 90)
        s += C(50 + 34 * math.cos(a), 50 + 34 * math.sin(a), 12, f)
    s += F("M74 22L86 20L82 32Z", K)
    return s


@icone("multi")
def _(c):
    s = cartinha(14, 22, c, 34, 48, -12) + cartinha(30, 18, c, 34, 48) + cartinha(46, 22, c, 34, 48, 12)
    s += naipe("♥", 47, 42, 18, W)
    s += C(78, 76, 15, Y) + T("3", 18, 78, 82.5)
    return s


@icone("arvore")
def _(c):
    s = L("M50 20L26 48M50 20L74 48M26 48L14 78M26 48L38 78M74 48L86 78", K, 4.5)
    s += C(50, 18, 12, Y) + C(26, 48, 11, c) + C(74, 48, 11, c) + C(14, 80, 9, c) + C(38, 80, 9, c) + C(86, 80, 9, P)
    return s


@icone("hash")
def _(c):
    s = cartinha(4, 34, c, 22, 32) + seta(30, 50, 46, 50)
    for i in range(5):
        s += R(54, 6 + i * 18, 40, 14, Y if i == 2 else "none", 3, "" if i == 2 else f'stroke="{K}" stroke-width="3.5"')
    s += T("#", 18, 38, 40, K)
    return s


@icone("heap")
def _(c):
    s = L("M50 18L28 46M50 18L72 46M28 46L16 76M28 46L40 76M72 46L60 76M72 46L84 76", K, 4)
    s += C(50, 16, 13, Y) + "".join(C(x, 46, 10, c) for x in (28, 72)) + "".join(C(x, 78, 8, c, 'opacity=".55"') for x in (16, 40, 60, 84))
    s += F("M44 4L50 -4L56 4Z", K)
    return s


# ♠ algoritmos ----------------------------------------------------------------
@icone("laco")
def _(c):
    s = L("M78 50A28 28 0 1 1 64 26", c, 10)
    s += F("M58 10L80 22L58 36Z", c)
    s += cartinha(40, 36, Y, 20, 28)
    return s


@icone("condicao")
def _(c):
    s = F("M50 6L82 38L50 70L18 38Z", c) + T("?", 26, 50, 47, W)
    s += L("M18 38H6V88M82 38H94V88", K, 4.5) + F("M0 82L6 92L12 82Z", K) + F("M88 82L94 92L100 82Z", K)
    s += C(30, 88, 0.1, K)
    return s


@icone("funcao")
def _(c):
    s = R(28, 22, 44, 56, c, 10) + T("f", 34, 50, 62, W)
    s += seta(2, 50, 24, 50) + seta(76, 50, 98, 50) + C(6, 50, 5, Y) + C(92, 32, 0.1, K)
    return s


@icone("linear")
def _(c):
    s = ""
    for i in range(6):
        s += cartinha(4 + i * 13, 50, c if i != 3 else Y, 11, 34)
    s += C(48, 30, 16, "none", f'stroke="{K}" stroke-width="6"') + L("M60 42L74 56", K, 8)
    return s


@icone("custo")
def _(c):
    s = L("M10 8V90H96", K, 5) + L("M14 84L90 16", c, 7) + L("M14 84C50 82 70 76 90 66", Y, 6)
    s += C(90, 16, 6, c)
    return s


@icone("insercao")
def _(c):
    s = ""
    for i, f in enumerate([c, c, None, c, c]):
        if f:
            s += cartinha(6 + i * 18, 46, f, 16, 40)
    s += cartinha(40, 6, Y, 16, 30) + seta(48, 38, 48, 48)
    return s


@icone("binaria")
def _(c):
    s = "".join(R(6 + i * 13, 84 - (16 + i * 10), 10, 16 + i * 10, Y if i == 3 else c, 2, 'opacity=".35"' if i < 3 else "") for i in range(7))
    return s + F("M45 98L52 89L59 98Z", K)


@icone("recursao")
def _(c):
    s = ""
    for i, f in enumerate([c, W, c, W, Y]):
        m = i * 9
        s += R(6 + m, 6 + m, 88 - 2 * m, 88 - 2 * m, f, 12 - i * 2)
    return s


@icone("merge")
def _(c):
    s = "".join(R(4 + i * 10, 8 + (2 - i) * 8, 8, 26 + i * 8, c, 2) for i in range(3))
    s += "".join(R(66 + i * 10, 8 + (2 - i) * 6, 8, 26 + i * 6, P, 2) for i in range(3))
    s += L("M18 46C18 60 50 54 50 66M80 46C80 60 50 54 50 66", K, 4.5)
    s += "".join(R(14 + i * 12, 96 - (12 + i * 4), 10, 12 + i * 4, Y if i % 2 else c, 2) for i in range(6))
    return s


@icone("backtracking")
def _(c):
    s = L("M10 88V56H50V20H86", K, 6) + L("M50 56H86V80", c, 6)
    s += L("M80 74L92 86M92 74L80 86", P, 5)
    s += L("M70 46C58 46 56 40 56 30", Y, 5) + F("M50 34L56 22L62 34Z", Y)
    s += C(10, 88, 6, c) + C(86, 20, 7, Y)
    return s


@icone("memo")
def _(c):
    s = R(14, 8, 64, 84, Y, 6) + R(14, 8, 64, 16, c, 6) + R(14, 18, 64, 6, c, 0)
    for i in range(4):
        s += R(24, 34 + i * 14, 30, 5, K, 2.5) + L(f"M60 {36 + i * 14}L64 {40 + i * 14}L71 {31 + i * 14}", c, 4)
    return s


@icone("quick")
def _(c):
    s = "".join(R(6 + i * 13, 88 - h, 10, h, Y if i == 3 else c, 2) for i, h in enumerate([46, 20, 64, 34, 80, 28, 56]))
    return s + L("M14 6H42M42 6L36 1M42 6L36 11M86 6H58M58 6L64 1M58 6L64 11", K, 4)


@icone("dados")
def _(c):
    def dado(x, y, rot, f, pontos):
        p = "".join(C(x + px, y + py, 4.2, W if f != Y else K) for px, py in pontos)
        return f'<g transform="rotate({rot} {x + 20} {y + 20})">{R(x, y, 40, 40, f, 8)}{p}</g>'
    s = dado(8, 30, -14, c, [(10, 10), (20, 20), (30, 30)])
    s += dado(50, 22, 12, Y, [(10, 10), (30, 10), (10, 30), (30, 30), (20, 20)])
    s += C(20, 86, 3, K) + C(32, 90, 3, K) + C(70, 82, 3, K)
    return s


# ♥ POO -----------------------------------------------------------------------
@icone("objeto")
def _(c):
    return F("M50 6L90 26V72L50 94L10 72V26Z", c) + F("M50 6L90 26L50 46L10 26Z", Y) + F("M50 46V94L10 72V26Z", "#000") .replace('fill="#000"', 'fill="#000" opacity=".18"')


@icone("atributo")
def _(c):
    s = F("M8 30L36 8H90V52H36Z", c).replace("Z", "Z") + C(26, 30, 6, W)
    s += R(44, 22, 36, 6, W, 3) + R(44, 34, 24, 6, Y, 3)
    s += L("M26 30C10 50 30 70 20 92", K, 3.5)
    return s


@icone("metodo")
def _(c):
    import math
    s = ""
    for i in range(8):
        a = math.radians(i * 45)
        s += f'<rect x="43" y="4" width="14" height="22" rx="3" fill="{c}" transform="rotate({i * 45} 50 50)"/>'
    s += C(50, 50, 32, c) + C(50, 50, 13, Y)
    return s


@icone("construtor")
def _(c):
    s = cartinha(8, 54, c, 28, 38) + cartinha(36, 54, Y, 28, 38) + cartinha(22, 18, P, 28, 34)
    s += f'<g transform="rotate(35 74 34)">{R(70, 20, 8, 58, K, 3)}{R(56, 8, 36, 18, c, 4)}</g>'
    return s


@icone("capsula")
def _(c):
    return (f'<g transform="rotate(-32 50 50)">' + F("M28 32H50V68H28A18 18 0 0 1 28 32Z", c) + F("M50 32H72A18 18 0 0 1 72 68H50Z", Y)
            + C(62, 44, 4, K) + C(74, 54, 4, K) + C(60, 58, 4, K) + "</g>")


@icone("chave")
def _(c):
    s = C(30, 50, 22, c) + C(30, 50, 9, W)
    s += R(46, 44, 50, 12, c, 3) + R(74, 54, 8, 16, c, 2) + R(86, 54, 8, 12, c, 2)
    s += C(30, 50, 0.1, K) + R(56, 47, 18, 6, Y, 3)
    return s


@icone("dataclass")
def _(c):
    s = R(12, 8, 76, 84, W, 8, f'stroke="{K}" stroke-width="5"') + R(12, 8, 76, 22, c, 8) + R(12, 22, 76, 8, c, 0)
    s += T("@", 16, 50, 25, W)
    for i in range(3):
        s += R(22, 42 + i * 16, 18, 8, K, 4) + R(46, 42 + i * 16, 32, 8, Y, 4)
    return s


@icone("enum")
def _(c):
    return naipe("♣", 28, 28, 40, K) + naipe("♥", 72, 28, 40, c) + naipe("♠", 28, 72, 40, K) + naipe("♦", 72, 72, 40, c)


@icone("heranca")
def _(c):
    s = R(30, 4, 40, 28, c, 6) + R(4, 66, 36, 28, Y, 6) + R(60, 66, 36, 28, P, 6)
    s += L("M22 66V50H78V66M50 50V40", K, 4.5) + F("M41 42L50 30L59 42Z", K)
    return s


@icone("poli")
def _(c):
    s = R(6, 8, 88, 14, K, 5) + L("M20 22V36M50 22V36M80 22V36", K, 4)
    s += C(20, 60, 15, c) + R(36, 46, 28, 28, Y, 4) + F("M80 44L96 74H64Z", P)
    s += L("M20 86H80", K, 3, 'stroke-dasharray="3 6"')
    return s


@icone("excecao")
def _(c):
    return F("M50 6L96 88H4Z", Y) + F("M50 6L96 88H4Z", "none").replace('fill="none"', f'fill="none" stroke="{K}" stroke-width="5" stroke-linejoin="round"') + R(45, 34, 10, 30, K, 5) + C(50, 75, 6, K)


@icone("tomada")
def _(c):
    s = R(4, 30, 40, 40, c, 10) + R(44, 38, 14, 8, K, 2) + R(44, 54, 14, 8, K, 2) + L("M4 50H-4", K, 6)
    s += R(62, 22, 34, 56, Y, 10) + R(70, 38, 8, 8, K, 2) + R(70, 54, 8, 8, K, 2)
    return s


@icone("classe")
def _(c):
    s = R(16, 10, 68, 80, W, 6, f'stroke="{K}" stroke-width="5"') + F("M16 16A6 6 0 0 1 22 10H78A6 6 0 0 1 84 16V34H16Z", c)
    s += L("M16 56H84", K, 4) + R(26, 40, 34, 6, K, 3) + R(26, 64, 42, 6, Y, 3) + R(26, 76, 28, 6, Y, 3)
    return s


# ♦ engenharia de software ----------------------------------------------------
@icone("teste")
def _(c):
    return C(50, 50, 44, c) + L("M28 52L44 68L74 34", W, 10)


@icone("limite")
def _(c):
    s = L("M8 60H92", K, 5) + "".join(L(f"M{x} 54V66", K, 3) for x in (26, 42, 58, 74))
    s += R(2, 40, 14, 40, Y, 4) + R(84, 40, 14, 40, Y, 4)
    s += F("M9 8L21 28H-3Z", c) + F("M91 8L103 28H79Z", c)
    s += cartinha(40, 18, "none", 20, 28).replace('fill="none"', f'fill="none" stroke="{K}" stroke-width="3" stroke-dasharray="4 4"')
    return s


@icone("invalido")
def _(c):
    s = R(22, 8, 56, 80, W, 8, f'stroke="{K}" stroke-width="5"') + T("11", 30, 50, 60, K)
    s += L("M14 14L86 86", P, 9)
    return s


@icone("doc")
def _(c):
    s = F("M16 4H64L86 26V96H16Z", W).replace(f'fill="{W}"', f'fill="{W}" stroke="{K}" stroke-width="5" stroke-linejoin="round"')
    s += F("M64 4V26H86", "none").replace('fill="none"', f'fill="none" stroke="{K}" stroke-width="5" stroke-linejoin="round"')
    s += T('"""', 24, 46, 50, c)
    s += R(28, 64, 46, 6, K, 3) + R(28, 78, 32, 6, Y, 3)
    return s


@icone("tipos")
def _(c):
    s = R(4, 50, 92, 46, K, 8) + R(14, 58, 22, 22, W, 3) + C(68, 69, 12, W)
    s += R(14, 8, 22, 22, c, 3) + C(68, 20, 12, Y) + seta(25, 34, 25, 52, K, 4) + seta(68, 36, 68, 52, K, 4)
    return s


@icone("semente")
def _(c):
    s = F("M50 92C26 92 22 64 50 50C78 64 74 92 50 92Z", c)
    s += L("M50 52V20", K, 5) + F("M50 30C30 30 22 18 22 6C40 6 50 16 50 30Z", Y) + F("M50 24C64 24 74 14 76 4C62 4 50 10 50 24Z", Y)
    s += T("42", 14, 50, 80, W)
    return s


@icone("cronometro")
def _(c):
    s = C(50, 56, 38, c) + C(50, 56, 29, W) + R(42, 4, 16, 10, K, 3) + R(47, 12, 6, 8, K, 2)
    s += L("M50 56V36M50 56L64 64", K, 5) + C(50, 56, 4, K) + L("M80 20L88 12", K, 5)
    return s


@icone("branch")
def _(c):
    s = L("M24 92V8M24 64C24 44 76 52 76 28", K, 6)
    return s + C(24, 84, 10, c) + C(24, 50, 10, c) + C(24, 16, 10, c) + C(76, 22, 11, Y)


@icone("refatorar")
def _(c):
    s = L("M6 30C16 6 26 54 36 28S50 10 46 36C42 52 30 30 24 40", P, 5)
    s += seta(52, 32, 66, 32)
    s += L("M72 32H96", c, 5)
    s += L("M6 76H94", c, 6) + C(6, 76, 5, c) + C(94, 76, 5, c)
    return s


@icone("ci")
def _(c):
    s = L("M30 30A28 28 0 1 1 22 64", c, 10) + F("M10 50L22 70L36 54Z", c)
    s += L("M36 52L46 62L66 40", K, 8)
    return s


@icone("commit")
def _(c):
    s = L("M8 66H92M30 66C30 36 48 32 70 32", K, 6)
    return s + C(18, 66, 10, c) + C(50, 66, 10, c) + C(82, 66, 10, c) + C(72, 32, 10, Y)


@icone("debug")
def _(c):
    s = R(10, 6, 80, 88, K, 8)
    for i, w in enumerate([40, 52, 30, 46, 36]):
        s += R(30, 18 + i * 15, w, 6, W if i != 2 else Y, 3)
    s += C(19, 51, 6, P) + R(-2, 42, 0.1, 0.1, K)
    return s


@icone("versao")
def _(c):
    s = F("M6 30L30 8H92V52H30Z", c) + C(22, 30, 6, W) + T("v1.0", 22, 62, 38, W)
    s += cartinha(26, 62, Y, 22, 30, -8) + cartinha(54, 62, P, 22, 30, 8)
    return s


# coringa ---------------------------------------------------------------------
@icone("bug")
def _(c):
    s = L("M22 40L6 30M22 58H4M24 76L8 88M78 40L94 30M78 58H96M76 76L92 88M42 16L34 4M58 16L66 4", K, 5)
    s += F("M50 18C34 18 22 34 22 56C22 78 34 94 50 94C66 94 78 78 78 56C78 34 66 18 50 18Z", c)
    s += L("M50 30V92", K, 4) + C(38, 52, 6, Y) + C(62, 52, 6, Y) + C(40, 74, 5, Y) + C(60, 74, 5, Y)
    s += F("M36 30C36 16 64 16 64 30Z", K)
    return s
