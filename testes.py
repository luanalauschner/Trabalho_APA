"""
testes.py — Harness (bancada) de testes da seção 4.2 do enunciado.

Para CADA fórmula φ, executa o protocolo:
  1. Classificar φ com um resolvedor de satisfatibilidade (PySAT): satisfatível ou não.
  2. Reduzir: I = reduzir(φ).
  3. Resolver I de forma exata com um resolvedor de Hitting Set (busca própria com poda;
     e, se o OR-Tools estiver instalado, também com o CP-SAT, como segunda opinião).
  4. Equivalência: o resolvedor do alvo diz "sim"  <=>  φ é satisfatível
     (inclui o caso insatisfatível, em que o alvo tem de dizer "não").
  5. Ida: se φ é satisfatível, ida(atribuição do resolvedor) precisa ser aceita por verificar.
  6. Volta: se I tem solução, volta(solução do resolvedor) precisa satisfazer φ, conferido
     pelo AVALIADOR INDEPENDENTE avaliarFormula (que não usa nada da redução).

Também roda algumas checagens do próprio verificar: pela definição de algoritmo de verificação
do Cormen (seção 34.2), nenhum certificado errado pode enganá-lo.
E confere que a instância gerada tem o tamanho previsto (u = 2n, n' + m conjuntos e k = n',
em que n' é o número de variáveis que aparecem em alguma cláusula).

Como rodar:
    python testes.py                         # 20 fórmulas aleatórias + exemplos fixos
    python testes.py --quantidade 40 --semente 123
    python testes.py --arquivo instancias/exemplos/insatisfativel_8_clausulas.cnf

Saídas: tabela no terminal e os arquivos resultados/resultados.csv e resultados/resultados.md.
O programa termina com código 0 se tudo passou e 1 se alguma checagem falhou.
"""

from __future__ import annotations

import argparse
import csv
import glob
import os
import random
import shutil
import sys
import tempfile
import time

from sat3 import carregarInstancia, salvarInstancia, avaliarFormula
from hitting_set import reduzir, verificar, ida, volta
from gerador import gerarFormula3CNF
from oraculos import (resolverSAT, resolverHittingSet, resolverHittingSetCPSAT,
                      ORTOOLS_DISPONIVEL)

PASTA = os.path.dirname(os.path.abspath(__file__))

# Tamanhos (n variáveis, razão m/n) usados no conjunto aleatório. Misturamos razões baixas
# (quase sempre satisfatível), perto de 4,26 (as mais difíceis) e altas (quase sempre
# insatisfatível). O gargalo é o resolvedor de Hitting Set, então n fica em até 14.
CONFIGURACOES = [
    (4, 2.0), (5, 6.0), (6, 3.0), (6, 8.0), (8, 4.3),
    (8, 7.0), (10, 3.0), (10, 4.3), (10, 6.0), (12, 4.3),
    (12, 2.5), (5, 9.0), (7, 4.3), (9, 5.5), (14, 3.5),
    (14, 4.3), (6, 10.0), (11, 4.0), (13, 4.5), (4, 8.0),
]


def gerarConjuntoAleatorio(quantidade: int, semente: int) -> list[str]:
    """Gera 'quantidade' fórmulas e grava em instancias/aleatorias/. Devolve os caminhos."""
    pasta = os.path.join(PASTA, "instancias", "aleatorias")
    os.makedirs(pasta, exist_ok=True)
    for antigo in glob.glob(os.path.join(pasta, "*.cnf")):
        os.remove(antigo)                       # recomeça do zero a cada execução
    g = random.Random(semente)
    caminhos = []
    for indice in range(quantidade):
        n, razao = CONFIGURACOES[indice % len(CONFIGURACOES)]
        m = max(1, round(n * razao))
        clausulas = gerarFormula3CNF(n, m, g)
        caminho = os.path.join(pasta, f"aleatoria_{indice + 1:02d}_n{n}_m{m}.cnf")
        salvarInstancia(caminho, n, clausulas, f"3-SAT aleatoria {indice + 1}: n={n}, m={m}, semente geral={semente}")
        caminhos.append(caminho)
    return caminhos


def checagensDoVerificador() -> list[str]:
    """verificar precisa aceitar o que é válido e REJEITAR o que é inválido."""
    falhas = []
    instancia = (4, [[0, 1], [2, 3], [0, 2]], 2)
    casos = [
        ([0, 2], True,  "solução válida"),
        ([0, 3], True,  "outra solução válida"),
        ([1, 2], True,  "solução válida usando o elemento 1"),
        ([1, 3], False, "não acerta o conjunto {0,2}"),
        ([0], False,    "não acerta o conjunto {2,3}"),
        ([0, 1, 2], False, "passa do orçamento k=2"),
        ([0, 7], False, "elemento fora do universo"),
        ([0, True], False, "elemento que não é inteiro"),
        ((2, 0), True,  "tupla também é aceita"),
        ([0, 0, 2], False, "elemento repetido (tamanho disfarçado acima de k)"),
        ("02", False,   "texto não é um conjunto de elementos"),
        (list(range(10**6)), False, "certificado gigante: rejeitado antes de ser percorrido"),
    ]
    for solucao, esperado, descricao in casos:
        if verificar(instancia, solucao) != esperado:
            falhas.append(f"verificar({solucao}) deveria ser {esperado} ({descricao})")
    return falhas


def checagensDoLeitorEDaReducao() -> list[str]:
    """carregarInstancia precisa aceitar o formato DIMACS e recusar arquivos malformados;
    reduzir precisa ter saída pequena mesmo quando o cabeçalho declara variáveis não usadas."""
    falhas = []
    casos = [
        ("p cnf 3 1\n1 -2 3 0\n", (3, [[1, -2, 3]]), "arquivo simples"),
        ("c comentário\np cnf 3 2\n1 2\n3 0 -1 -2 -3 0\n", (3, [[1, 2, 3], [-1, -2, -3]]),
         "cláusula em várias linhas e duas cláusulas na mesma linha"),
        ("p cnf 3 1\n1 2 3 0\n%\n0\n\n", (3, [[1, 2, 3]]), "final no estilo SATLIB"),
        ("1 2 3 0\n", None, "sem cabeçalho"),
        ("p cnf 3 2\n1 2 3 0\n", None, "número de cláusulas diferente do declarado"),
        ("p cnf 3 1\n1 2 4 0\n", None, "variável fora do intervalo"),
        ("p cnf 3 1\n0\n", None, "cláusula vazia"),
        ("p cnf 3 1\n1 2 x 0\n", None, "token que não é número"),
        ("p cnf -2 0\n", None, "número de variáveis negativo"),
        ("p cnf 3 1\np cnf 9 1\n1 2 3 0\n", None, "cabeçalho duplicado"),
        ("1 2 3 0\np cnf 3 1\n", None, "cláusula antes do cabeçalho"),
        ("p cnf 3 1\n1 -1 2 0\n", None, "variável repetida (modo estrito)"),
    ]
    pasta = tempfile.mkdtemp()
    try:
        for indice, (texto, esperado, descricao) in enumerate(casos):
            caminho = os.path.join(pasta, f"caso{indice}.cnf")
            with open(caminho, "w", encoding="utf-8") as f:
                f.write(texto)
            try:
                obtido = carregarInstancia(caminho)
            except ValueError:
                obtido = None
            if obtido != esperado:
                falhas.append(f"carregarInstancia: {descricao}: esperado {esperado}, obtido {obtido}")
    finally:
        shutil.rmtree(pasta, ignore_errors=True)

    # Um milhão de variáveis declaradas, só três usadas: a saída não pode crescer com n.
    u, familia, k = reduzir((10**6, [[1, -2, 3]]))
    if not (u == 2 * 10**6 and k == 3 and familia == [[0, 1], [2, 3], [4, 5], [0, 3, 4]]):
        falhas.append(f"reduzir com variáveis não usadas: saída inesperada (k={k}, {len(familia)} conjuntos)")
    return falhas


def testarFormula(caminho: str) -> dict:
    """Aplica os passos 1 a 6 a uma fórmula e devolve um dicionário com os resultados."""
    # estrito=False: aceita também a definição de 3-CNF do Cormen (três literais distintos).
    # As fórmulas aleatórias já seguem a convenção mais rígida do enunciado.
    n, clausulas = carregarInstancia(caminho, estrito=False)
    r = {"arquivo": os.path.relpath(caminho, PASTA).replace(os.sep, "/"), "n": n, "m": len(clausulas)}

    # Passo 1: oráculo de satisfatibilidade
    t0 = time.perf_counter()
    satisfativel, atribuicao = resolverSAT(n, clausulas)
    r["tempo_sat_s"] = time.perf_counter() - t0
    r["phi_satisfativel"] = satisfativel

    # Passo 2: redução
    t0 = time.perf_counter()
    instancia = reduzir((n, clausulas))
    r["tempo_reducao_s"] = time.perf_counter() - t0
    u, familia, k = instancia
    r["u"], r["conjuntos"], r["k"] = u, len(familia), k
    # Checagem do tamanho da saída (Cormen, seção 34.1: tempo polinomial se mede pelo
    # tamanho da codificação). Com n' = número de variáveis que aparecem em alguma cláusula,
    # a instância deve ter u = 2n, n' + m conjuntos, 2n' + 3m números listados e k = n',
    # ou seja, tamanho linear na entrada (n' ≤ 3m).
    n_usadas = len({abs(l) for c in clausulas for l in c})
    m = len(clausulas)
    r["tamanho_ok"] = (u == 2 * n and len(familia) == n_usadas + m and k == n_usadas
                       and sum(len(s) for s in familia) == 2 * n_usadas + 3 * m)

    # Passo 3: resolver o Hitting Set de forma exata (busca própria) e, se houver, CP-SAT
    t0 = time.perf_counter()
    solucao = resolverHittingSet(instancia)
    r["tempo_hitting_set_s"] = time.perf_counter() - t0
    r["hs_sim"] = solucao is not None
    if solucao is not None and not verificar(instancia, solucao):
        r["hs_sim"] = "SOLUÇÃO INVÁLIDA"         # o próprio resolvedor errou

    solucao_cpsat = resolverHittingSetCPSAT(instancia)
    if solucao_cpsat == "indisponivel":
        r["cpsat_sim"] = "-"
    else:
        r["cpsat_sim"] = solucao_cpsat is not None

    # Passo 4: equivalência (nos dois sentidos, inclusive o caso "não")
    r["equivalencia_ok"] = (r["hs_sim"] is True) == satisfativel
    if r["cpsat_sim"] != "-":
        r["equivalencia_ok"] = r["equivalencia_ok"] and (r["cpsat_sim"] == satisfativel)

    # Passo 5: ida
    if satisfativel:
        solucao_ida = ida(n, clausulas, instancia, atribuicao)
        r["ida_ok"] = verificar(instancia, solucao_ida)
    else:
        r["ida_ok"] = "n/a"                      # não há atribuição para traduzir

    # Passo 6: volta, conferida pelo avaliador independente.
    # Aplicamos a volta a TODAS as soluções que os resolvedores acharam (busca própria e
    # CP-SAT), pois a volta tem de funcionar para QUALQUER solução válida. Uma solução que
    # o verificar rejeita é um erro do resolvedor e reprova o teste (não é descartada).
    solucoes_encontradas = [s for s in (solucao, solucao_cpsat) if isinstance(s, list)]
    if solucoes_encontradas:
        r["volta_ok"] = all(
            verificar(instancia, s)
            and avaliarFormula(n, clausulas, volta(n, clausulas, instancia, s))
            for s in solucoes_encontradas
        )
    else:
        r["volta_ok"] = "n/a"                    # instância "não": não há solução para traduzir

    r["passou"] = (r["tamanho_ok"] is True
                   and r["equivalencia_ok"] is True
                   and r["ida_ok"] in (True, "n/a")
                   and r["volta_ok"] in (True, "n/a"))
    return r


def simNao(valor) -> str:
    if valor is True:
        return "sim"
    if valor is False:
        return "não"
    return str(valor)


def main() -> int:
    analisador = argparse.ArgumentParser(description="Harness de testes da redução 3-SAT -> Hitting Set.")
    analisador.add_argument("--quantidade", type=int, default=20, help="número de fórmulas aleatórias (mínimo 10)")
    analisador.add_argument("--semente", type=int, default=2026, help="semente do sorteio")
    analisador.add_argument("--arquivo", action="append", help="testa só este arquivo .cnf (pode repetir)")
    argumentos = analisador.parse_args()

    # A tabela usa caracteres como "φ". No Windows, com a saída redirecionada para arquivo,
    # o Python usaria a codificação cp1252 e pararia com UnicodeEncodeError; forçamos UTF-8.
    # (IDLE e Jupyter usam uma saída sem reconfigure; nesses casos, não mexemos nela.)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("Oráculo de satisfatibilidade: PySAT (Glucose 4)")
    print("Oráculo de Hitting Set: busca própria com poda" + (" + OR-Tools CP-SAT" if ORTOOLS_DISPONIVEL else " (OR-Tools não instalado)"))
    print()

    falhas_verificador = checagensDoVerificador()
    print("Checagens do verificador:", "OK" if not falhas_verificador else "FALHOU")
    for f in falhas_verificador:
        print("   -", f)
    falhas_leitor = checagensDoLeitorEDaReducao()
    print("Checagens do leitor e da redução:", "OK" if not falhas_leitor else "FALHOU")
    for f in falhas_leitor:
        print("   -", f)
    falhas_checagens = falhas_verificador + falhas_leitor
    print()

    if argumentos.arquivo:
        caminhos = argumentos.arquivo
    else:
        if argumentos.quantidade < 10:
            print("Aviso: o enunciado pede pelo menos 10 fórmulas aleatórias.")
        exemplos = sorted(glob.glob(os.path.join(PASTA, "instancias", "exemplos", "*.cnf")))
        caminhos = exemplos + gerarConjuntoAleatorio(argumentos.quantidade, argumentos.semente)

    resultados = []
    cabecalho = f"{'arquivo':<52} {'n':>3} {'m':>3} {'u':>3} {'|F|':>4} {'k':>3} {'tam':>3}  {'φ SAT?':>6} {'HS sim?':>7} {'CP-SAT':>6}  {'equiv':>5} {'ida':>4} {'volta':>5}  {'t HS (s)':>8}"
    print(cabecalho)
    print("-" * len(cabecalho))
    for caminho in caminhos:
        r = testarFormula(caminho)
        resultados.append(r)
        print(f"{r['arquivo']:<52} {r['n']:>3} {r['m']:>3} {r['u']:>3} {r['conjuntos']:>4} {r['k']:>3} {simNao(r['tamanho_ok']):>3}  "
              f"{simNao(r['phi_satisfativel']):>6} {simNao(r['hs_sim']):>7} {simNao(r['cpsat_sim']):>6}  "
              f"{simNao(r['equivalencia_ok']):>5} {simNao(r['ida_ok']):>4} {simNao(r['volta_ok']):>5}  "
              f"{r['tempo_hitting_set_s']:>8.4f}")

    # Gravação dos resultados
    pasta_resultados = os.path.join(PASTA, "resultados")
    os.makedirs(pasta_resultados, exist_ok=True)
    campos = list(resultados[0].keys())
    with open(os.path.join(pasta_resultados, "resultados.csv"), "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(resultados)
    with open(os.path.join(pasta_resultados, "resultados.md"), "w", encoding="utf-8") as f:
        f.write("# Resultados do harness de testes\n\n")
        f.write("| arquivo | n | m | u | conjuntos | k | tamanho ok? | φ satisfatível? | Hitting Set sim? | CP-SAT sim? | equivalência | ida | volta | tempo Hitting Set (s) |\n")
        f.write("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|\n")
        for r in resultados:
            f.write(f"| {r['arquivo']} | {r['n']} | {r['m']} | {r['u']} | {r['conjuntos']} | {r['k']} | {simNao(r['tamanho_ok'])} | "
                    f"{simNao(r['phi_satisfativel'])} | {simNao(r['hs_sim'])} | {simNao(r['cpsat_sim'])} | "
                    f"{simNao(r['equivalencia_ok'])} | {simNao(r['ida_ok'])} | {simNao(r['volta_ok'])} | "
                    f"{r['tempo_hitting_set_s']:.4f} |\n")

    total = len(resultados)
    passaram = sum(1 for r in resultados if r["passou"])
    satisfativeis = sum(1 for r in resultados if r["phi_satisfativel"])
    print()
    print(f"Fórmulas testadas: {total}  (satisfatíveis: {satisfativeis}, insatisfatíveis: {total - satisfativeis})")
    print(f"Passaram em todas as checagens: {passaram}/{total}")
    print("Resultados gravados em resultados/resultados.csv e resultados/resultados.md")
    tudo_ok = passaram == total and not falhas_checagens
    print("RESULTADO FINAL:", "TODOS OS TESTES PASSARAM" if tudo_ok else "HÁ FALHAS")
    return 0 if tudo_ok else 1


if __name__ == "__main__":
    sys.exit(main())
