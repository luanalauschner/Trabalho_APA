"""
gerador.py — Gera fórmulas 3-SAT aleatórias (convenção do enunciado: três literais por
cláusula, sobre três variáveis distintas).

Modelo aleatório usado (o "modelo uniforme" clássico de 3-SAT aleatório):
  para cada uma das m cláusulas,
    * sorteia 3 variáveis distintas entre x1..xn;
    * para cada uma, sorteia com probabilidade 1/2 se ela aparece negada ou não.

Curiosidade útil para os testes (transição de fase): quando a razão m/n (cláusulas por
variável) passa de aproximadamente 4,26, as fórmulas aleatórias passam a ser quase sempre
INSATISFATÍVEIS; bem abaixo disso, quase sempre SATISFATÍVEIS. Por isso o conjunto de testes
mistura razões baixas e altas: assim testamos os dois casos (respostas "sim" e "não").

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
    if hasattr(sys.stdout, "reconfigure"):     # IDLE e Jupyter não têm reconfigure
        sys.stdout.reconfigure(encoding="utf-8")   # evita erro de codificação no Windows
    print(f"Fórmula gravada em {argumentos.saida}")
