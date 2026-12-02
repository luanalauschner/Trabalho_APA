"""
oraculos.py — "Oráculos" de teste: resolvedores EXATOS usados só para conferir a redução.

O enunciado (seção 4.2) permite bibliotecas externas aqui, porque estes resolvedores não fazem
parte da redução; eles servem de "juízes" independentes:

  1) resolverSAT(n, clausulas):  diz se a fórmula é satisfatível e devolve uma atribuição.
     Usa a biblioteca PySAT (resolvedor Glucose 4). Se a PySAT não estiver instalada, usa
     uma busca com retrocesso (algoritmo DPLL simplificado) escrita aqui mesmo.

  2) resolverHittingSet(instancia):  resolve o Hitting Set de forma exata com uma BUSCA
     PRÓPRIA COM PODA (ramificação e poda), escrita pela dupla.
     IMPORTANTE: esse resolvedor é genérico. Ele NÃO sabe que a instância veio de uma
     fórmula; trata a entrada como um Hitting Set qualquer. Por isso a comparação
     "o resolvedor do alvo diz sim  <=>  a fórmula é satisfatível" é um teste honesto.

  3) resolverHittingSetCPSAT(instancia):  segunda opinião usando o OR-Tools CP-SAT
     (opcional; só roda se a biblioteca 'ortools' estiver instalada).
"""

from __future__ import annotations

# ========================================================================================
# 1) Oráculo de satisfatibilidade
# ========================================================================================
try:
    from pysat.solvers import Glucose4       # pacote "python-sat" no pip
    PYSAT_DISPONIVEL = True
except ImportError:                           # pragma: sem PySAT, usamos o plano B
    PYSAT_DISPONIVEL = False


def resolverSAT(n: int, clausulas: list[list[int]]):
    """Devolve (satisfativel: bool, atribuicao: dict ou None)."""
    if PYSAT_DISPONIVEL:
        with Glucose4(bootstrap_with=clausulas) as resolvedor:
            if not resolvedor.solve():
                return False, None
            modelo = resolvedor.get_model() or []      # lista como [1, -2, 3, ...]
            atribuicao = {i: False for i in range(1, n + 1)}  # variáveis ausentes: Falso
            for literal in modelo:
                if 1 <= abs(literal) <= n:
                    atribuicao[abs(literal)] = literal > 0
            return True, atribuicao
    return _dpll(n, clausulas)


def _dpll(n: int, clausulas: list[list[int]]):
    """Plano B: busca com retrocesso (DPLL) com propagação de cláusulas unitárias.

    Ideia: escolher uma variável, tentar Verdadeiro, simplificar a fórmula; se der
    contradição, voltar e tentar Falso. "Propagação unitária": se uma cláusula ficou com
    um único literal ainda livre, esse literal é obrigado a ser verdadeiro.
    """
    def simplificar(cls, literal):
        nova = []
        for c in cls:
            if literal in c:
                continue                       # cláusula já satisfeita: some
            reduzida = [l for l in c if l != -literal]
            if not reduzida:
                return None                    # cláusula ficou vazia: contradição
            nova.append(reduzida)
        return nova

    def busca(cls, atrib):
        # propagação unitária
        while True:
            unitarias = [c[0] for c in cls if len(c) == 1]
            if not unitarias:
                break
            cls = simplificar(cls, unitarias[0])
            if cls is None:
                return None
            atrib = {**atrib, abs(unitarias[0]): unitarias[0] > 0}
        if not cls:
            return atrib
        variavel = abs(cls[0][0])
        for literal in (variavel, -variavel):
            nova = simplificar(cls, literal)
            if nova is not None:
                r = busca(nova, {**atrib, variavel: literal > 0})
                if r is not None:
                    return r
        return None

    r = busca([list(c) for c in clausulas], {})
    if r is None:
        return False, None
    return True, {i: r.get(i, False) for i in range(1, n + 1)}


# ========================================================================================
# 2) Oráculo de Hitting Set: busca própria com poda (ramificação e poda)
# ========================================================================================
def resolverHittingSet(instancia):
    """Devolve uma lista H com |H| ≤ k que acerta todos os conjuntos, ou None se não existir.

    ALGORITMO (árvore de busca limitada, técnica clássica para Hitting Set com conjuntos
    pequenos; ver Cygan et al., "Parameterized Algorithms", capítulo 3):
      * Se todos os conjuntos já foram acertados -> achamos uma solução.
      * Se o orçamento acabou (k = 0) e ainda há conjunto não acertado -> beco sem saída.
      * Senão, pegamos um conjunto S ainda não acertado. QUALQUER solução precisa conter
        algum elemento de S. Então ramificamos: para cada e em S, colocamos e em H,
        gastamos 1 do orçamento e continuamos recursivamente.
      Escolhemos sempre o MENOR conjunto não acertado, para ter menos ramos.
      Com conjuntos de tamanho no máximo 3, a árvore tem no máximo 3^k folhas.

    PODA (cota inferior): se encontramos t conjuntos não acertados que são DISJUNTOS entre
    si, toda solução precisa de pelo menos t elementos novos (um para cada). Se t for maior
    que o orçamento restante, cortamos o ramo sem explorá-lo.
    """
    u, familia, k = instancia
    conjuntos = [frozenset(s) for s in familia]
    if any(len(s) == 0 for s in conjuntos):
        return None                            # conjunto vazio nunca pode ser acertado

    def cota_inferior(nao_acertados):
        """Conta, de forma gulosa, conjuntos não acertados disjuntos entre si."""
        usados = set()
        t = 0
        for s in sorted(nao_acertados, key=len):
            if usados.isdisjoint(s):
                usados |= s
                t += 1
        return t

    def busca(H: frozenset, orcamento: int):
        nao_acertados = [s for s in conjuntos if H.isdisjoint(s)]
        if not nao_acertados:
            return H
        if orcamento == 0:
            return None
        if cota_inferior(nao_acertados) > orcamento:
            return None                        # poda
        S = min(nao_acertados, key=len)
        for e in sorted(S):
            r = busca(H | {e}, orcamento - 1)
            if r is not None:
                return r
        return None

    resultado = busca(frozenset(), k)
    return None if resultado is None else sorted(resultado)


# ========================================================================================
# 3) Segunda opinião (opcional): OR-Tools CP-SAT
# ========================================================================================
try:
    from ortools.sat.python import cp_model
    ORTOOLS_DISPONIVEL = True
except ImportError:                            # pragma: biblioteca opcional
    ORTOOLS_DISPONIVEL = False


def resolverHittingSetCPSAT(instancia):
    """Modelo de programação por restrições:
         variável booleana y_e para cada elemento e (y_e = 1 significa e ∈ H);
         para cada conjunto S:  soma de y_e (e em S) ≥ 1   (S é acertado);
         soma de todos os y_e ≤ k                          (orçamento).
    Devolve a lista H ou None. Se o OR-Tools não estiver instalado, devolve a string
    "indisponivel".
    """
    if not ORTOOLS_DISPONIVEL:
        return "indisponivel"
    u, familia, k = instancia
    modelo = cp_model.CpModel()
    y = [modelo.NewBoolVar(f"y{e}") for e in range(u)]
    for S in familia:
        modelo.Add(sum(y[e] for e in S) >= 1)
    modelo.Add(sum(y) <= k)
    resolvedor = cp_model.CpSolver()
    resolvedor.parameters.num_workers = 1
    status = resolvedor.Solve(modelo)
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return [e for e in range(u) if resolvedor.Value(y[e])]
    return None
