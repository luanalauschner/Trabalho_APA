"""
sat3.py — Tudo o que diz respeito ao problema de origem: 3-SAT.

Este arquivo contém:
  * carregarInstancia(arquivo): lê uma fórmula 3-SAT de um arquivo no formato DIMACS CNF;
  * salvarInstancia(...): grava uma fórmula no formato DIMACS CNF;
  * avaliarFormula(...): o AVALIADOR INDEPENDENTE exigido pelo enunciado (seção 4.2, passo 6),
    que diz se uma atribuição de verdadeiro/falso satisfaz a fórmula.

------------------------------------------------------------------------------------------
Como representamos uma fórmula dentro do programa
------------------------------------------------------------------------------------------
Seguimos a convenção usada por praticamente todos os resolvedores de satisfatibilidade
(a convenção do formato DIMACS):

  * As variáveis são numeradas 1, 2, ..., n.
  * Um LITERAL é um número inteiro diferente de zero:
        +i  representa a variável x_i
        -i  representa a negação de x_i  (lê-se "não x_i")
  * Uma CLÁUSULA é uma lista (ou tupla) de três literais, por exemplo [1, -3, 4],
    que significa (x1 OU não x3 OU x4).
  * A FÓRMULA é a lista de cláusulas, todas ligadas por E.

Exemplo: a fórmula (x1 ∨ ¬x2 ∨ x3) ∧ (¬x1 ∨ x2 ∨ x4) fica
    n = 4
    clausulas = [[1, -2, 3], [-1, 2, 4]]

Uma ATRIBUIÇÃO é um dicionário {variável: valor}, por exemplo {1: True, 2: False, 3: True, 4: False}.

------------------------------------------------------------------------------------------
O formato de arquivo DIMACS CNF (padrão das competições de satisfatibilidade)
------------------------------------------------------------------------------------------
    c linhas que começam com "c" são comentários
    p cnf 4 2          <- linha do problema: "p cnf <número de variáveis> <número de cláusulas>"
    1 -2 3 0           <- cada cláusula termina com o número 0
    -1 2 4 0
"""

from __future__ import annotations


def carregarInstancia(arquivo: str, estrito: bool = True) -> tuple[int, list[list[int]]]:
    """Lê uma instância de 3-SAT de um arquivo no formato DIMACS CNF.

    Devolve a tupla (n, clausulas), em que n é o número de variáveis e clausulas
    é uma lista de listas de literais.

    Há duas definições de "3-CNF" em uso, e conferimos a escolhida:
      * estrito=True (padrão, convenção do ENUNCIADO): três literais sobre três variáveis
        DISTINTAS. Exemplo aceito: (x1 ∨ ¬x2 ∨ x3).
      * estrito=False (definição do CORMEN, seção 34.4): três literais DISTINTOS. Aceita
        também cláusulas como (x1 ∨ ¬x1 ∨ ¬x2), que o livro usa no próprio exemplo.
    Nos dois casos, um literal repetido, como (x1 ∨ x1 ∨ x2), é rejeitado, porque a
    cláusula não teria três literais distintos. Avisamos com um erro claro, em vez de
    produzir uma redução errada silenciosamente.
    """
    n = None                 # número de variáveis declarado na linha "p cnf"
    m_declarado = None       # número de cláusulas declarado na linha "p cnf"
    clausulas: list[list[int]] = []
    atual: list[int] = []    # literais da cláusula que está sendo lida (pode ocupar várias linhas)

    with open(arquivo, "r", encoding="utf-8") as f:
        for linha in f:
            linha = linha.strip()
            if not linha or linha.startswith("c") or linha.startswith("%"):
                # Linha vazia, comentário, ou o "%" que alguns arquivos antigos usam no final.
                continue
            if linha.startswith("p"):
                partes = linha.split()
                if len(partes) != 4 or partes[1] != "cnf":
                    raise ValueError(f"Linha de problema inválida: {linha!r}")
                n = int(partes[2])
                m_declarado = int(partes[3])
                continue
            # Linha com números: acumulamos literais até encontrar o 0, que fecha a cláusula.
            for token in linha.split():
                literal = int(token)
                if literal == 0:
                    clausulas.append(atual)
                    atual = []
                else:
                    atual.append(literal)

    if atual:  # tolera arquivo cuja última cláusula não terminou com 0
        clausulas.append(atual)
    if n is None:
        raise ValueError("Arquivo sem a linha 'p cnf <variáveis> <cláusulas>'.")
    if m_declarado is not None and m_declarado != len(clausulas):
        raise ValueError(
            f"O cabeçalho declara {m_declarado} cláusulas, mas o arquivo tem {len(clausulas)}."
        )

    # Conferência da definição escolhida (ver docstring), e de que as variáveis estão em 1..n.
    for indice, clausula in enumerate(clausulas):
        variaveis = [abs(l) for l in clausula]
        if len(clausula) != 3 or len(set(clausula)) != 3:
            raise ValueError(
                f"A cláusula {indice} ({clausula}) não tem exatamente três literais distintos."
            )
        if estrito and len(set(variaveis)) != 3:
            raise ValueError(
                f"A cláusula {indice} ({clausula}) repete uma variável. A convenção do "
                f"enunciado exige três variáveis distintas; use estrito=False para aceitar "
                f"a definição do Cormen (três literais distintos)."
            )
        if any(v < 1 or v > n for v in variaveis):
            raise ValueError(f"A cláusula {indice} ({clausula}) usa variável fora de 1..{n}.")

    return n, clausulas


# O enunciado escreve o nome com acento ("carregarInstância"). Python aceita acentos em
# nomes, então oferecemos os dois nomes, que apontam para a mesma função.
carregarInstância = carregarInstancia


def salvarInstancia(arquivo: str, n: int, clausulas: list[list[int]], comentario: str = "") -> None:
    """Grava a fórmula no formato DIMACS CNF (o mesmo formato que carregarInstancia lê)."""
    with open(arquivo, "w", encoding="utf-8") as f:
        for linha in comentario.splitlines():
            f.write(f"c {linha}\n")
        f.write(f"p cnf {n} {len(clausulas)}\n")
        for clausula in clausulas:
            f.write(" ".join(str(l) for l in clausula) + " 0\n")


def valorDoLiteral(literal: int, atribuicao: dict[int, bool]) -> bool:
    """Valor de verdade de um literal: x_i vale atribuicao[i]; não x_i vale o contrário."""
    valor_da_variavel = atribuicao[abs(literal)]
    return valor_da_variavel if literal > 0 else not valor_da_variavel


def avaliarFormula(n: int, clausulas: list[list[int]], atribuicao: dict[int, bool]) -> bool:
    """AVALIADOR INDEPENDENTE: devolve True se a atribuição satisfaz a fórmula.

    Ele não usa nada da redução nem dos resolvedores: aplica diretamente a definição.
      * Uma cláusula (OU de literais) é verdadeira se PELO MENOS UM literal for verdadeiro.
      * A fórmula (E de cláusulas) é verdadeira se TODAS as cláusulas forem verdadeiras.

    Também exige que a atribuição dê um valor booleano a cada uma das n variáveis;
    uma atribuição incompleta é considerada inválida.
    """
    for variavel in range(1, n + 1):
        if variavel not in atribuicao or not isinstance(atribuicao[variavel], bool):
            return False
    return all(
        any(valorDoLiteral(literal, atribuicao) for literal in clausula)
        for clausula in clausulas
    )


def formulaComoTexto(clausulas: list[list[int]]) -> str:
    """Escreve a fórmula de forma legível, por exemplo (x1 ∨ ¬x2 ∨ x3) ∧ (...)."""
    def literal_texto(l: int) -> str:
        return f"x{l}" if l > 0 else f"¬x{-l}"
    return " ∧ ".join("(" + " ∨ ".join(literal_texto(l) for l in c) + ")" for c in clausulas)
