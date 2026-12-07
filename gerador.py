"""
Modelo aleatório usado (o "modelo uniforme" clássico de 3-SAT aleatório):
  para cada uma das m cláusulas,
    * sorteia 3 variáveis distintas entre x1..xn;
    * para cada uma, sorteia com probabilidade 1/2 se ela aparece negada ou não.


Uso pela linha de comando (opcional):
    python gerador.py 8 30 instancias/minha.cnf --semente 7
"""

from __future__ import annotations

import argparse
import random
import sys

from sat3 import salvarInstancia


def gerarFormula3CNF(n: int, m: int, gerador: random.Random) -> list[list[int]]:
    """Devolve uma lista de m cláusulas aleatórias sobre as variáveis 1..n (n ≥ 3)."""
    if n < 3:
        raise ValueError("São necessárias pelo menos 3 variáveis para cláusulas com 3 variáveis distintas.")
    clausulas = []
    for _ in range(m):
        variaveis = gerador.sample(range(1, n + 1), 3)       # 3 variáveis distintas
        clausula = [v if gerador.random() < 0.5 else -v for v in variaveis]
        clausulas.append(clausula)
    return clausulas


if __name__ == "__main__":
    analisador = argparse.ArgumentParser(description="Gera uma fórmula 3-SAT aleatória em DIMACS CNF.")
    analisador.add_argument("n", type=int, help="número de variáveis")
    analisador.add_argument("m", type=int, help="número de cláusulas")
    analisador.add_argument("saida", help="arquivo .cnf de saída")
    analisador.add_argument("--semente", type=int, default=None, help="semente do sorteio (reprodutibilidade)")
    argumentos = analisador.parse_args()
    g = random.Random(argumentos.semente)
    cls = gerarFormula3CNF(argumentos.n, argumentos.m, g)
    salvarInstancia(argumentos.saida, argumentos.n, cls,
                    f"3-SAT aleatoria: n={argumentos.n}, m={argumentos.m}, semente={argumentos.semente}")
    if hasattr(sys.stdout, "reconfigure"):   
        sys.stdout.reconfigure(encoding="utf-8")   # evita erro de codificação no Windows
    print(f"Fórmula gravada em {argumentos.saida}")
