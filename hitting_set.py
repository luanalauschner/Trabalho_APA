"""
hitting_set.py — A redução 3-SAT ≤p Hitting Set e as funções exigidas pelo enunciado.

Funções obrigatórias (seção 4.1 do enunciado):
  * reduzir(instancia)                               -> instância de Hitting Set (u, familia, k)
  * verificar(instancia, solucao)                    -> True se 'solucao' é solução válida
  * ida(n, clausulas, instancia, atribuicao)         -> solução do Hitting Set
  * volta(n, clausulas, instancia, solucao)          -> atribuição que satisfaz a fórmula

==========================================================================================
O PROBLEMA HITTING SET (versão de decisão, como no Anexo A do enunciado)
==========================================================================================
Entrada: um universo U = {0, 1, ..., u-1}, uma família F de subconjuntos de U e um inteiro k.
Pergunta: existe H ⊆ U com |H| ≤ k que "acerta" (intersecta) TODOS os conjuntos de F?
"Acertar" um conjunto S significa ter pelo menos um elemento em comum com S.

Formato no programa:  instancia = (u, familia, k), com familia = lista de listas de elementos.
                      solucao   = lista de elementos (o conjunto H).

==========================================================================================
A IDEIA DA REDUÇÃO (construção)
==========================================================================================
Dada a fórmula φ com variáveis x1..xn e cláusulas C1..Cm, seja V' o conjunto das variáveis
que APARECEM em alguma cláusula e n' = |V'| (n' ≤ 3m, e n' = n quando todas aparecem):

1) UNIVERSO: um elemento para cada LITERAL possível, u = 2n:
       literal  x_i   -> elemento 2(i-1)        (número par)
       literal ¬x_i   -> elemento 2(i-1) + 1    (número ímpar)
   Exemplo: x1->0, ¬x1->1, x2->2, ¬x2->3, x3->4, ¬x3->5, ...
   O universo entra na instância só como o NÚMERO u (cerca de log u bits); os elementos de
   variáveis que não aparecem não são listados em nenhum conjunto e nunca são úteis em H.

2) CONJUNTOS DE VARIÁVEL (n' conjuntos): para cada variável x_i de V', o conjunto {x_i, ¬x_i}.
   Para acertá-lo, H precisa escolher x_i ou ¬x_i (ou os dois).
   -> "escolher um elemento deste conjunto" = "decidir o valor da variável".

3) CONJUNTOS DE CLÁUSULA (m conjuntos): para cada cláusula (l1 ∨ l2 ∨ l3), o conjunto {l1, l2, l3}.
   Para acertá-lo, H precisa conter pelo menos um literal da cláusula.
   -> "acertar a cláusula" = "pelo menos um literal dela é verdadeiro".

4) ORÇAMENTO: k = n'.
   Os n' conjuntos de variável são disjuntos dois a dois, então qualquer H que acerte todos
   eles tem pelo menos n' elementos. Com |H| ≤ n', H tem EXATAMENTE um elemento de cada par
   e nenhum outro: escolhe x_i ou ¬x_i, nunca os dois. É isso que impede a "trapaça" de
   deixar uma variável verdadeira e falsa ao mesmo tempo.

Por que só as variáveis que aparecem? O cabeçalho DIMACS pode declarar muito mais variáveis
do que as usadas (por exemplo, "p cnf 1000000 1"). Escrever n custa só log n bits; se
criássemos um par para cada variável declarada, a saída teria tamanho proporcional a n,
exponencial no tamanho da entrada. Com pares só para V', a saída tem 2n' + 3m números, cada
um com no máximo os bits de um literal da entrada mais um: tamanho LINEAR na entrada.
As variáveis fora de V' não afetam a satisfatibilidade (qualquer valor serve para elas).

Tamanho da instância gerada: u = 2n (um número), n' + m conjuntos, 2n' + 3m elementos listados.
Tempo: O(m log m) por causa da ordenação de V' (linear sem ordenar): polinomial.

Observação (definição de 3-CNF do Cormen, seção 34.4): o livro exige só três literais
DISTINTOS por cláusula, o que permite cláusulas como (x1 ∨ ¬x1 ∨ x2). A construção funciona
também nesse caso: o conjunto da cláusula contém x1 e ¬x1, e como H sempre escolhe um dos
dois, esse conjunto é sempre acertado, assim como a cláusula é sempre verdadeira.

A redução usa apenas a INSTÂNCIA, nunca a resposta: ela não sabe (e não precisa saber) se a
fórmula é satisfatível.

Essa construção é a mesma ideia usada na prova clássica 3-SAT ≤p Vertex Cover (Garey e Johnson):
"gadgets" (peças) de variável que forçam uma escolha, e gadgets de cláusula que exigem que a
escolha satisfaça a cláusula. Como Hitting Set permite conjuntos de tamanho 3, os triângulos
do Vertex Cover viram simplesmente um conjunto de três elementos.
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
    """Recebe a instância de 3-SAT (n, clausulas) e devolve a instância (u, familia, k)
    de Hitting Set, no formato do Anexo A do enunciado.

    Para facilitar a leitura, a família vem nesta ordem (nenhuma função depende dela):
        primeiro os n' conjuntos de variável {x_i, ¬x_i}, depois os m conjuntos de cláusula.
    """
    n, clausulas = instancia
    u = 2 * n                                     # um elemento por literal
    usadas = variaveisUsadas(clausulas)

    familia: list[list[int]] = []
    # Passo 2 da construção: um conjunto por variável que aparece.
    for i in usadas:
        familia.append([elementoDoLiteral(+i), elementoDoLiteral(-i)])
    # Passo 3 da construção: um conjunto por cláusula.
    for clausula in clausulas:
        familia.append([elementoDoLiteral(l) for l in clausula])

    k = len(usadas)                               # Passo 4: orçamento k = n'
    return (u, familia, k)


# ----------------------------------------------------------------------------------------
# verificar  (o verificador polinomial do Hitting Set — é o "certificado" da classe NP)
# ----------------------------------------------------------------------------------------
def verificar(instancia: tuple[int, list[list[int]], int], solucao) -> bool:
    """True se 'solucao' é uma solução válida de 'instancia', isto é:
        (a) é uma lista (ou tupla, ou conjunto) com no máximo k elementos;
        (b) os elementos são inteiros do universo {0, ..., u-1}, sem repetição;
        (c) intersecta todos os conjuntos da família.

    Este é o "algoritmo de verificação" A(x, y) da seção 34.2 do Cormen: x é a instância
    e y é o certificado (o conjunto H). Duas exigências do livro guiam o código:
      * NENHUM certificado pode enganar o verificador quando a resposta é "não". Por isso
        rejeitamos tudo que não seja exatamente um conjunto válido (inclusive elementos
        repetidos, que poderiam esconder um H "maior que k" disfarçado).
      * O verificador precisa rodar em tempo polinomial no tamanho da INSTÂNCIA, mesmo que
        alguém entregue um certificado gigantesco. Por isso o tamanho do certificado é
        conferido ANTES de percorrê-lo: se tiver mais de k itens, rejeitamos na hora.

    Custo: O(k + soma dos tamanhos dos conjuntos) — linear no tamanho da instância.
    Isso mostra que Hitting Set está em NP.
    Esta função é genérica: funciona para QUALQUER instância de Hitting Set, não só as
    produzidas por reduzir.
    """
    u, familia, k = instancia
    # (a) formato e tamanho do certificado, conferidos antes de qualquer laço sobre ele
    if not isinstance(solucao, (list, tuple, set, frozenset)):
        return False
    if len(solucao) > k:
        return False
    # (b) cada elemento deve ser um inteiro do universo (bool é rejeitado de propósito)
    for e in solucao:
        if not isinstance(e, int) or isinstance(e, bool) or e < 0 or e >= u:
            return False
    H = set(solucao)
    if len(H) != len(solucao):
        return False                              # elemento repetido: não é um conjunto
    # (c) cada conjunto da família precisa ter algum elemento em H
    for conjunto in familia:
        if not any(e in H for e in conjunto):
            return False
    return True


# ----------------------------------------------------------------------------------------
# ida  (sentido "φ satisfatível  =>  instância 'sim'" da prova, escrito como algoritmo)
# ----------------------------------------------------------------------------------------
def ida(n: int, clausulas: list[list[int]], instancia, atribuicao: dict[int, bool]) -> list[int]:
    """Dada uma atribuição que satisfaz a fórmula, devolve uma solução do Hitting Set.

    Regra: para cada variável de V', coloca em H o elemento do literal que ficou VERDADEIRO:
        x_i = Verdadeiro -> elemento de x_i ;   x_i = Falso -> elemento de ¬x_i.

    Por que isso funciona (prova do sentido de ida):
      * |H| = n' = k, porque escolhemos exatamente um elemento por variável de V'.
      * Cada conjunto de variável {x_i, ¬x_i} é acertado, pois um dos dois foi escolhido.
      * Cada conjunto de cláusula é acertado: como a atribuição satisfaz a fórmula, a
        cláusula tem algum literal verdadeiro; a variável dele está em V', então o elemento
        desse literal está em H.
    """
    H = []
    for i in variaveisUsadas(clausulas):
        literal_verdadeiro = +i if atribuicao[i] else -i
        H.append(elementoDoLiteral(literal_verdadeiro))
    return H


# ----------------------------------------------------------------------------------------
# volta  (sentido "instância 'sim'  =>  φ satisfatível" da prova, escrito como algoritmo)
# ----------------------------------------------------------------------------------------
def volta(n: int, clausulas: list[list[int]], instancia, solucao) -> dict[int, bool]:
    """Dada QUALQUER solução válida H do Hitting Set, devolve uma atribuição que satisfaz φ.

    Regra: x_i = Verdadeiro se o elemento de x_i está em H; caso contrário, Falso.
    A atribuição cobre as n variáveis (é o formato de certificado do 3-SAT); as variáveis
    fora de V' ficam Falso, valor que não afeta nenhuma cláusula.

    Por que isso funciona (prova do sentido de volta):
      * H acerta os n' conjuntos de variável, que são disjuntos, e |H| ≤ k = n'.
        Logo H tem EXATAMENTE um elemento de cada par {x_i, ¬x_i} e nenhum outro.
        Então "x_i ∈ H" e "¬x_i ∈ H" nunca acontecem juntos: a atribuição é consistente,
        e o literal que está em H é justamente o literal que ficou verdadeiro.
      * H acerta cada conjunto de cláusula {l1, l2, l3}: algum l_j está em H, logo l_j é
        verdadeiro e a cláusula é satisfeita. Como isso vale para todas, φ é satisfeita.

    Observação: não usamos nenhum resolvedor aqui; a tradução é direta e roda em O(n + |H|).
    """
    H = set(solucao)
    return {i: (elementoDoLiteral(+i) in H) for i in range(1, n + 1)}
