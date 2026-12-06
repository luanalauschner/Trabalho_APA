"""
experimentos.py — Reproduz os números citados na seção 12 de EXPLICACAO.md.

  1) Exatidão do resolvedor de Hitting Set (busca com poda) em instâncias GENÉRICAS,
     que não vêm da redução: compara com uma força bruta que testa todos os subconjuntos.
  2) Tempo da busca própria em fórmulas aleatórias de razão m/n = 4,3 (mínimo, média, máximo).

Como rodar:
    python experimentos.py                   # padrão: 3000 instâncias, n = 20 e 30, 5 fórmulas cada
    python experimentos.py --tamanhos 20 30 40 --repeticoes 3
"""

from __future__ import annotations

import argparse
import itertools
import random
import sys
import time

from hitting_set import reduzir, verificar
from gerador import gerarFormula3CNF
from oraculos import resolverHittingSet


def existeHittingSetForcaBruta(instancia) -> bool:
    """Testa todos os subconjuntos de U com no máximo k elementos (só para instâncias pequenas)."""
    u, familia, k = instancia
    conjuntos = [set(s) for s in familia]
    for tamanho in range(min(k, u) + 1):
        for H in itertools.combinations(range(u), tamanho):
            escolhidos = set(H)
            if all(escolhidos & s for s in conjuntos):
                return True
    return False


def experimentoExatidao(quantidade: int, gerador: random.Random) -> None:
    for _ in range(quantidade):
        u = gerador.randint(1, 9)
        familia = [gerador.sample(range(u), gerador.randint(1, min(u, 5)))
                   for _ in range(gerador.randint(0, 12))]
        k = gerador.randint(0, u)
        instancia = (u, familia, k)
        solucao = resolverHittingSet(instancia)
        if (solucao is not None) != existeHittingSetForcaBruta(instancia):
            raise AssertionError(f"Resolvedor discorda da força bruta em {instancia}")
        if solucao is not None and not verificar(instancia, solucao):
            raise AssertionError(f"Resolvedor devolveu solução inválida em {instancia}")
    print(f"1) {quantidade} instâncias genéricas: o resolvedor concordou com a força bruta em todas.")


def experimentoTempo(tamanhos: list[int], repeticoes: int, gerador: random.Random) -> None:
    print(f"2) Tempo da busca própria, fórmulas aleatórias com m = 4,3n ({repeticoes} por tamanho):")
    print(f"   {'n':>3} {'m':>4}  {'mínimo (s)':>10} {'média (s)':>10} {'máximo (s)':>10}  satisfatíveis")
    for n in tamanhos:
        m = round(4.3 * n)
        tempos, sim = [], 0
        for _ in range(repeticoes):
            clausulas = gerarFormula3CNF(n, m, gerador)
            inicio = time.perf_counter()
            solucao = resolverHittingSet(reduzir((n, clausulas)))
            tempos.append(time.perf_counter() - inicio)
            sim += solucao is not None
        print(f"   {n:>3} {m:>4}  {min(tempos):>10.3f} {sum(tempos) / len(tempos):>10.3f} "
              f"{max(tempos):>10.3f}  {sim} de {repeticoes}")


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):     # IDLE e Jupyter não têm reconfigure
        sys.stdout.reconfigure(encoding="utf-8")
    analisador = argparse.ArgumentParser(description="Experimentos citados na EXPLICACAO.md.")
    analisador.add_argument("--semente", type=int, default=2026)
    analisador.add_argument("--quantidade", type=int, default=3000, help="instâncias genéricas do experimento 1")
    analisador.add_argument("--tamanhos", type=int, nargs="+", default=[20, 30], help="valores de n do experimento 2")
    analisador.add_argument("--repeticoes", type=int, default=5, help="fórmulas por tamanho no experimento 2")
    argumentos = analisador.parse_args()
    gerador = random.Random(argumentos.semente)
    experimentoExatidao(argumentos.quantidade, gerador)
    experimentoTempo(argumentos.tamanhos, argumentos.repeticoes, gerador)


if __name__ == "__main__":
    main()
