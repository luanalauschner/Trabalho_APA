# Trabalho Prático — Redução 3-SAT ≤p Hitting Set

Disciplina: Projeto e Análise de Algoritmos — Reduções entre Problemas e NP-Completude.
Nomes: Lana Silva (202265112B) e Luana Lauschner (202265062C)
Problema-alvo da dupla: **Hitting Set**. Linguagem: **Python 3** (testado com Python 3.12).

> Quer entender a matéria e o código do zero? Leia **[EXPLICACAO.md](EXPLICACAO.md)**.

## A redução em uma tabela

Dada uma fórmula φ em 3-CNF (forma normal conjuntiva com três literais por cláusula) com variáveis x1..xn e cláusulas C1..Cm, seja V′ o conjunto das n′ variáveis que aparecem em alguma cláusula (n′ = n quando todas aparecem):

| Parte da instância de Hitting Set | Construção                                                            |
| --------------------------------- | --------------------------------------------------------------------- |
| Universo U                        | um elemento por literal: x*i* → 2(*i*−1), ¬x*i* → 2(*i*−1)+1 (u = 2n) |
| Conjuntos de variável             | {x*i*, ¬x*i*} para cada variável de V′ (força escolher um valor)      |
| Conjuntos de cláusula             | {ℓ1, ℓ2, ℓ3} para cada cláusula (força um literal verdadeiro)         |
| Orçamento                         | k = n′ (impede escolher x*i* e ¬x*i* ao mesmo tempo)                  |

φ é satisfatível ⇔ existe H ⊆ U com |H| ≤ n′ que intersecta todos os conjuntos. A redução roda em tempo O(m log m), e a saída tem tamanho linear na entrada medida em bits, mesmo quando o cabeçalho declara variáveis não usadas (por isso os pares são só para V′; veja a seção 13.4 de EXPLICACAO.md).

## Funções exigidas pelo enunciado

| Função                                                                  | Arquivo          | O que faz                                                                                                                    |
| ----------------------------------------------------------------------- | ---------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| `carregarInstancia(arquivo, estrito=True)` (também `carregarInstância`) | `sat3.py`        | Lê uma fórmula 3-SAT em formato DIMACS CNF e devolve `(n, clausulas)`; `estrito=False` aceita a definição de 3-CNF do Cormen |
| `reduzir(instancia)`                                                    | `hitting_set.py` | Devolve `(u, familia, k)` no formato do Anexo A                                                                              |
| `verificar(instancia, solucao)`                                         | `hitting_set.py` | Verificador polinomial do Hitting Set (rejeita certificados grandes demais antes de lê-los)                                  |
| `ida(n, clausulas, instancia, atribuicao)`                              | `hitting_set.py` | Atribuição que satisfaz φ → solução do Hitting Set                                                                           |
| `volta(n, clausulas, instancia, solucao)`                               | `hitting_set.py` | Qualquer solução do Hitting Set → atribuição que satisfaz φ                                                                  |
| `avaliarFormula(n, clausulas, atribuicao)`                              | `sat3.py`        | Avaliador independente da fórmula (passo 6 da validação)                                                                     |

A redução e as traduções usam só Python puro. Bibliotecas externas aparecem apenas nos oráculos de teste (`oraculos.py`).

## Como rodar

```bash
# 1) (opcional, mas recomendado) instalar os oráculos externos
pip install -r requirements.txt

# 2) rodar o harness: 4 exemplos fixos + 20 fórmulas aleatórias
#    (apaga e regera instancias/aleatorias/ e resultados/ a cada execução)
python testes.py

# 3) (opcional) reproduzir os números da seção 12 de EXPLICACAO.md (de alguns segundos a cerca de um minuto, dependendo da máquina)
python experimentos.py

# outras opções
python testes.py --quantidade 40 --semente 123
python testes.py --arquivo instancias/exemplos/insatisfativel_8_clausulas.cnf

# gerar uma fórmula aleatória avulsa
python gerador.py 8 30 instancias/minha.cnf --semente 7
```

A PySAT é obrigatória para os testes (é o oráculo de satisfatibilidade). O OR-Tools é opcional: sem ele, a segunda opinião com CP-SAT é pulada.

## Protocolo de validação (seção 4.2 do enunciado)

Para cada fórmula: (1) classifica φ com PySAT; (2) reduz; (3) resolve o Hitting Set de forma exata com busca própria com poda e com OR-Tools CP-SAT; (4) confere que o alvo diz "sim" se e somente se φ é satisfatível; (5) confere que `verificar` aceita `ida(atribuição)`; (6) confere que `volta(solução)` satisfaz φ segundo o avaliador independente, para cada solução encontrada.

O harness também confere o tamanho da instância gerada (u = 2n, n′ + m conjuntos, k = n′), testa o próprio `verificar` com certificados errados e testa o leitor com arquivos malformados.

Última execução (semente 2026): **24 fórmulas (incluindo o exemplo de 3-CNF do Cormen e uma fórmula com variáveis declaradas e não usadas), 17 satisfatíveis e 7 insatisfatíveis, 24/24 aprovadas**. A tabela completa fica em `resultados/resultados.md`.

## Estrutura

```
sat3.py            leitura/escrita DIMACS e avaliador independente
hitting_set.py     reduzir, verificar, ida, volta
oraculos.py        resolvedores exatos usados nos testes (PySAT, busca própria, CP-SAT)
gerador.py         gerador de fórmulas 3-SAT aleatórias
testes.py          harness de testes
experimentos.py    experimentos citados na EXPLICACAO.md (exatidão do resolvedor e tempos)
instancias/        exemplos fixos e fórmulas aleatórias geradas
resultados/        resultados da última execução (CSV e Markdown)
EXPLICACAO.md      explicação completa da matéria e do código, com referências
```

## Referências principais

Karp (1972), "Reducibility among Combinatorial Problems"; Garey e Johnson (1979), _Computers and Intractability_; Cormen e outros, _Introduction to Algorithms_, 3ª edição, capítulo 34 e seção 35.3 (a seção 13 de EXPLICACAO.md liga cada parte do trabalho ao livro); Sipser, _Introdução à Teoria da Computação_, capítulo 7; Kleinberg e Tardos, _Algorithm Design_, capítulo 8. A lista completa, com links para notas de aula, está no final de [EXPLICACAO.md](EXPLICACAO.md).
