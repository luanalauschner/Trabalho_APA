"""
Funções: reduzir, verificar, ida e volta.
Instância: (u, familia, k) com U = {0..u-1} e família de listas. Solução: lista H com |H| <= k
que intersecta todos os conjuntos da família.

Redução (V' = variáveis que aparecem nas cláusulas, n' = |V'| <= 3m):
- Universo u = 2n: x_i -> 2(i-1) (par) e ¬x_i -> 2(i-1)+1 (ímpar). Só u entra na instância.
- n' pares {x_i, ¬x_i} para variáveis em V' (escolhem o valor da variável).
- m conjuntos {l1, l2, l3} para as cláusulas (exigem ao menos um literal verdadeiro).
- Limite k = n': como os pares são disjuntos, H pega exatamente 1 literal de cada par.

Filtrar V' evita inflar a saída se o DIMACS declarar n alto com poucas cláusulas
(saída linear: 2n' + 3m elementos; tempo O(m log m) se ordenar V'). Funciona com
literais repetidos/opostos na cláusula (Cormen, 34.4) e segue a lógica de 3-SAT ->
Vertex Cover (Garey & Johnson), mas com conjuntos de 3 elementos em vez de triângulos.
"""

from __future__ import annotations


# ----------------------------------------------------------------------------------------
# Funções auxiliares
# ----------------------------------------------------------------------------------------
def elementoDoLiteral(literal: int) -> int:
    """x_i -> 2(i-1);   ¬x_i -> 2(i-1)+1.   (literal no formato DIMACS: +i ou -i)"""
    i = abs(literal)
    return 2 * (i - 1) + (0 if literal > 0 else 1)


def variaveisUsadas(clausulas: list[list[int]]) -> list[int]:
    """V': as variáveis que aparecem em alguma cláusula, em ordem crescente."""
    return sorted({abs(literal) for clausula in clausulas for literal in clausula})


# ----------------------------------------------------------------------------------------
# reduzir
# ----------------------------------------------------------------------------------------
def reduzir(instancia: tuple[int, list[list[int]]]) -> tuple[int, list[list[int]], int]:
    n, clausulas = instancia
    u = 2 * n                                     # um elemento por literal
    usadas = variaveisUsadas(clausulas)

    familia: list[list[int]] = []

    for i in usadas:
        familia.append([elementoDoLiteral(+i), elementoDoLiteral(-i)])

    for clausula in clausulas:
        familia.append([elementoDoLiteral(l) for l in clausula])

    k = len(usadas)                               # Passo 4: orçamento k = n'
    return (u, familia, k)


# ----------------------------------------------------------------------------------------
# verificar: o verificador polinomial do Hitting Set, é o "certificado" da classe NP
# ----------------------------------------------------------------------------------------
def verificar(instancia: tuple[int, list[list[int]], int], solucao) -> bool:
    """True se 'solucao' é uma solução válida de 'instancia', isto é:
        (a) é uma lista (ou tupla, ou conjunto) com no máximo k elementos;
        (b) os elementos são inteiros do universo {0, ..., u-1}, sem repetição;
        (c) intersecta todos os conjuntos da família.

    Custo: O(k + soma dos tamanhos dos conjuntos) — linear no tamanho da instância.
    Isso mostra que Hitting Set está em NP.
    Esta função é genérica: funciona para QUALQUER instância de Hitting Set, não só as
    produzidas por reduzir.
    """
    u, familia, k = instancia
  
    if not isinstance(solucao, (list, tuple, set, frozenset)):
        return False
    if len(solucao) > k:
        return False
  
    for e in solucao:
        if not isinstance(e, int) or isinstance(e, bool) or e < 0 or e >= u:
            return False
    H = set(solucao)
    if len(H) != len(solucao):
        return False                              # elemento repetido: não é um conjunto

    for conjunto in familia:
        if not any(e in H for e in conjunto):
            return False
    return True


# ----------------------------------------------------------------------------------------
# ida: sentido "φ satisfatível, com instância 'sim'" da prova.
# ----------------------------------------------------------------------------------------
def ida(n: int, clausulas: list[list[int]], instancia, atribuicao: dict[int, bool]) -> list[int]:
    """Dada uma atribuição que satisfaz a fórmula, devolve uma solução do Hitting Set.

    Regra: para cada variável de V', coloca em H o elemento do literal que ficou VERDADEIRO:
        x_i = Verdadeiro -> elemento de x_i ;   x_i = Falso -> elemento de ¬x_i.
    """
    H = []
    for i in variaveisUsadas(clausulas):
        literal_verdadeiro = +i if atribuicao[i] else -i
        H.append(elementoDoLiteral(literal_verdadeiro))
    return H


# ----------------------------------------------------------------------------------------
# volta: sentido "instância 'sim', com φ satisfatível" da prova.
# ----------------------------------------------------------------------------------------
def volta(n: int, clausulas: list[list[int]], instancia, solucao) -> dict[int, bool]:
    """Dada QUALQUER solução válida H do Hitting Set, devolve uma atribuição que satisfaz φ.

    Regra: x_i = Verdadeiro se o elemento de x_i está em H; caso contrário, Falso.
    A atribuição cobre as n variáveis (é o formato de certificado do 3-SAT); as variáveis
    fora de V' ficam Falso, valor que não afeta nenhuma cláusula.
    """
    H = set(solucao)
    return {i: (elementoDoLiteral(+i) in H) for i in range(1, n + 1)}
