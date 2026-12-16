"""Gera o kit do Baralho do Clube: SVG de cada carta, verso e baralho.json.

Uso: python3 gerar.py <pasta-de-saida>
As cartas saem com o texto convertido em contorno: abrem iguais em qualquer máquina.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dados import CARTAS, CORINGA, ORDEM_NAIPES, TEMAS, dificuldade  # noqa: E402
from icones import I, K, P, W, Y, naipe  # noqa: E402
from texto import texto  # noqa: E402

COR = {"♠": "#2346c8", "♥": "#e8414a", "♣": "#14a06a", "♦": "#f08c00"}
TOM = {"♠": "#2346c8", "♥": "#d42f3a", "♣": "#0e7f53", "♦": "#b35f00"}  # frase: mais escura, para ler
NOME = {"♣": "paus", "♥": "copas", "♠": "espadas", "♦": "ouros"}
FELTRO = "#0f5a44"
LARG, ALT = 250, 350


def arquivo(valor, n):
    return "coringa" if valor == "*" else f"{valor}-{NOME[n]}"


def moldura(miolo, rotulo):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {LARG} {ALT}" width="{LARG}" height="{ALT}" role="img" aria-label="{rotulo}">'
            f'<rect x="1" y="1" width="248" height="348" rx="14" fill="#fff" stroke="#dedede" stroke-width="1.5"/>{miolo}</svg>\n')


def canto(valor, n, cor):
    if valor == "*":
        estrela = "M20 30L24.5 39.5L35 41L27.5 48L29.5 58.5L20 53.5L10.5 58.5L12.5 48L5 41L15.5 39.5Z"
        return f'<path d="{estrela}" fill="{cor}"/>'
    t, _ = texto(valor, "Outfit-ExtraBold", 34 if len(valor) == 1 else 28, 20, 48, cor)
    return t + naipe(n, 20, 64, 20, cor)


def cantos(valor, n, cor):
    c = canto(valor, n, cor)
    return c + f'<g transform="rotate(180 125 175)">{c}</g>'


def numero(valor, n, conceito, frase, ic, cor, tom):
    caixa = 136
    s = f'<g transform="translate({125 - caixa / 2} 60) scale({caixa / 100})">{I[ic](cor)}</g>'
    s += texto(conceito, "Outfit-Bold", 22, 125, 242, K, maxw=190, minimo=15)[0]
    s += texto(frase, "Outfit-Medium", 14, 125, 264, tom, maxw=184, minimo=10.5)[0]
    return s


PELE = ["#f2c39b", "#d99b70", "#b8794f", "#8d5a3b"]
CABELO = ["#1b1d2a", "#5a3a22", "#2b2b2b", "#7a4a1e"]


def meia(valor, n, ic, cor, k):
    pele, cabelo = PELE[k % 4], CABELO[(k + 1) % 4]
    if valor == "K":
        chapeu = f'<path d="M99 68L105 44L117 58L125 38L133 58L145 44L151 68Z" fill="{Y}" stroke="{K}" stroke-width="3" stroke-linejoin="round"/>'
        extra = ''
    elif valor == "Q":
        chapeu = (f'<path d="M98 84C98 52 152 52 152 84L146 112C150 76 100 76 104 112Z" fill="{cabelo}"/>'
                  f'<path d="M106 64L113 52L119 61L125 49L131 61L137 52L144 64Z" fill="{Y}" stroke="{K}" stroke-width="3" stroke-linejoin="round"/>')
        extra = ""
    else:
        chapeu = (f'<path d="M96 72C100 50 150 46 156 72Z" fill="{cor}"/><rect x="94" y="68" width="62" height="8" rx="4" fill="{K}"/>'
                  f'<path d="M146 54C156 44 164 48 166 52" stroke="{Y}" stroke-width="5" fill="none" stroke-linecap="round"/>')
        extra = ""
    return (f'<path d="M62 175C62 139 82 123 125 123S188 139 188 175Z" fill="{cor}"/>'
            f'<path d="M104 125L125 151L146 125Z" fill="#fff"/>'
            f'<circle cx="125" cy="94" r="25" fill="{pele}"/>{extra}'
            f'<circle cx="116" cy="94" r="3" fill="{K}"/><circle cx="134" cy="94" r="3" fill="{K}"/>'
            f'<path d="M117 105Q125 111 133 105" stroke="{K}" stroke-width="2.5" fill="none" stroke-linecap="round"/>{chapeu}'
            f'<circle cx="172" cy="128" r="25" fill="#fff" stroke="{K}" stroke-width="3"/>'
            f'<g transform="translate(155 111) scale(.34)">{I[ic](cor)}</g>')


def figura(valor, n, titulo, ic, cor, k):
    m = meia(valor, n, ic, cor, k)
    s = (f'<defs><clipPath id="metade"><rect x="40" y="22" width="170" height="153"/></clipPath></defs>'
         f'<rect x="40" y="22" width="170" height="306" rx="8" fill="{cor}" fill-opacity=".1"/>'
         f'<g clip-path="url(#metade)">{m}</g>'
         f'<g transform="rotate(180 125 175)"><g clip-path="url(#metade)">{m}</g></g>'
         f'<rect x="40" y="22" width="170" height="306" rx="8" fill="none" stroke="{cor}" stroke-width="3"/>'
         f'<rect x="40" y="161" width="170" height="28" fill="{K}"/>')
    s += texto(titulo, "Outfit-Bold", 15, 125, 180.5, "#fff", maxw=156, minimo=10)[0]
    return s


def coringa(cor, frase):
    s = f'<rect x="40" y="22" width="170" height="306" rx="8" fill="{cor}" fill-opacity=".08"/>'
    s += f'<g transform="translate(57 62) scale(1.36)">{I["bug"](cor)}</g>'
    s += texto("Coringa", "Outfit-Bold", 24, 125, 242, K)[0]
    s += texto(frase, "Outfit-Medium", 14, 125, 264, cor, maxw=160, minimo=10.5)[0]
    return s


def verso():
    p = ""
    seq = ["♠", "♥", "♣", "♦"]
    for r in range(9):
        for c in range(6):
            p += naipe(seq[(r + c) % 4], 30 + c * 38 + (r % 2) * 19, 36 + r * 36, 16, "#ffffff")
    s = (f'<rect x="12" y="12" width="226" height="326" rx="9" fill="{FELTRO}"/>'
         f'<defs><clipPath id="feltro"><rect x="12" y="12" width="226" height="326" rx="9"/></clipPath></defs>'
         f'<g clip-path="url(#feltro)" opacity=".14">{p}</g>'
         f'<rect x="20" y="20" width="210" height="310" rx="6" fill="none" stroke="{Y}" stroke-width="2"/>'
         f'<circle cx="125" cy="158" r="56" fill="{Y}"/>')
    s += "".join(naipe(g, 104 + i * 14, 132, 12, FELTRO) for i, g in enumerate(["♠", "♥", "♣", "♦"]))
    s += texto("{ }", "JetBrainsMono-Bold", 40, 125, 174, FELTRO)[0]
    s += texto("Clube de Jogos", "Outfit-Bold", 19, 125, 248, "#fff")[0]
    s += texto("do Córrego Rico · Baralho", "Outfit-Medium", 14, 125, 270, "#cfe3d8")[0]
    return moldura(s, "Verso do Baralho do Clube")


def main(saida):
    os.makedirs(os.path.join(saida, "svg"), exist_ok=True)
    catalogo = []
    k = 0
    for n in ORDEM_NAIPES:
        cor, tom = COR[n], TOM[n]
        for valor, conceito, titulo, frase, codigo, ling, aula, ic in CARTAS[n]:
            if titulo:
                miolo = figura(valor, n, titulo, ic, cor, k)
                k += 1
            else:
                miolo = numero(valor, n, conceito, frase, ic, cor, tom)
            nome = arquivo(valor, n)
            rotulo = f"{valor}{n} {titulo or conceito}"
            with open(os.path.join(saida, "svg", nome + ".svg"), "w") as f:
                f.write(moldura(cantos(valor, n, cor) + miolo, rotulo))
            catalogo.append({
                "carta": f"{valor}{n}", "valor": valor, "naipe": n, "naipe_nome": NOME[n], "tema": TEMAS[n],
                "conceito": conceito, "titulo": titulo or conceito, "frase": frase,
                "codigo": codigo, "linguagem": ling, "dificuldade": dificuldade(valor),
                "aula": aula, "icone": ic, "arquivo": nome,
            })
    _, conceito, _, frase, codigo, ling, _, _ = CORINGA
    for i, cor in enumerate(("#e8414a", K), start=1):
        nome = f"coringa-{i}"
        with open(os.path.join(saida, "svg", nome + ".svg"), "w") as f:
            f.write(moldura(cantos("*", None, cor) + coringa(cor, frase), "Coringa"))
        catalogo.append({"carta": "*", "valor": "*", "naipe": None, "naipe_nome": None, "tema": "coringa",
                         "conceito": conceito, "titulo": conceito, "frase": frase, "codigo": codigo,
                         "linguagem": ling, "dificuldade": None, "aula": None, "icone": "bug", "arquivo": nome})
    with open(os.path.join(saida, "svg", "verso.svg"), "w") as f:
        f.write(verso())
    dados = {
        "nome": "Baralho do Clube",
        "serie": "Clube de Jogos do Córrego Rico",
        "livro": "Estruturas de Dados em Python",
        "versao": "1.0.0",
        "licenca": "CC BY 4.0, Josimar Viana Silva",
        "tamanho_mm": [63, 88],
        "tamanho_px": [LARG, ALT],
        "naipes": {n: {"nome": NOME[n], "tema": TEMAS[n], "cor": COR[n]} for n in ORDEM_NAIPES},
        "dificuldade": {"1": "básico (A a 4)", "2": "intermediário (5 a 8)", "3": "avançado (9 a K)"},
        "verso": "verso",
        "cartas": catalogo,
    }
    with open(os.path.join(saida, "baralho.json"), "w") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)
    print(f"{len(catalogo)} cartas + verso em {saida}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "saida")
