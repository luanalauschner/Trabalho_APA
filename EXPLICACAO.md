# Explicação completa: a matéria e o código, do zero

> Este arquivo foi escrito para quem **não sabe nada** do assunto. Ele começa explicando o que é um algoritmo eficiente, passa pelas classes P e NP, explica o que é uma redução, apresenta os problemas 3-SAT e Hitting Set, mostra a redução com um exemplo feito à mão, prova que ela está correta e, por fim, explica cada arquivo do código e como os testes funcionam.
>
> Se você só quer rodar o programa, veja o `README.md`. As referências usadas estão no final deste arquivo.

---

## Sumário

1. [O que é um algoritmo "rápido" e um algoritmo "lento"](#1-o-que-é-um-algoritmo-rápido-e-um-algoritmo-lento)
2. [Problemas de decisão](#2-problemas-de-decisão)
3. [A classe P e a classe NP](#3-a-classe-p-e-a-classe-np)
4. [Redução polinomial: transformar um problema em outro](#4-redução-polinomial-transformar-um-problema-em-outro)
5. [NP-difícil, NP-completo e o Teorema de Cook e Levin](#5-np-difícil-np-completo-e-o-teorema-de-cook-e-levin)
6. [O problema de origem: 3-SAT](#6-o-problema-de-origem-3-sat)
7. [O problema-alvo: Hitting Set](#7-o-problema-alvo-hitting-set)
8. [A redução 3-SAT para Hitting Set, passo a passo](#8-a-redução-3-sat-para-hitting-set-passo-a-passo)
9. [A prova de que a redução está correta](#9-a-prova-de-que-a-redução-está-correta)
10. [Conclusão: Hitting Set é NP-completo](#10-conclusão-hitting-set-é-np-completo)
11. [O código, arquivo por arquivo](#11-o-código-arquivo-por-arquivo)
12. [Os testes: o que eles provam e como ler o resultado](#12-os-testes-o-que-eles-provam-e-como-ler-o-resultado)
13. [O trabalho à luz do livro do Cormen](#13-o-trabalho-à-luz-do-livro-do-cormen)
14. [Perguntas que o professor pode fazer](#14-perguntas-que-o-professor-pode-fazer)
15. [Glossário](#15-glossário)
16. [Referências](#16-referências)

---

## 1. O que é um algoritmo "rápido" e um algoritmo "lento"

Um **algoritmo** é uma receita passo a passo para resolver um problema. Para comparar algoritmos, medimos quantos passos eles dão em função do **tamanho da entrada**, que chamamos de *n*.

- Um algoritmo é **polinomial** quando o número de passos cresce como uma potência de *n*: *n*, *n*², *n*³... Na prática, esses são considerados **eficientes**.
- Um algoritmo é **exponencial** quando o número de passos cresce como 2ⁿ, 3ⁿ... Esses ficam inviáveis muito rápido.

Veja a diferença (supondo um bilhão de passos por segundo):

| n | n² passos | 2ⁿ passos |
|---|---|---|
| 10 | 100 (instantâneo) | 1.024 (instantâneo) |
| 30 | 900 (instantâneo) | cerca de 1 bilhão (1 segundo) |
| 60 | 3.600 (instantâneo) | cerca de 10¹⁸ (mais de 30 anos) |
| 100 | 10.000 (instantâneo) | cerca de 10³⁰ (muito mais que a idade do universo) |

Essa é a grande pergunta da área de **complexidade computacional**: quais problemas têm algoritmo polinomial e quais (aparentemente) não têm?

## 2. Problemas de decisão

Para estudar isso de forma organizada, a teoria trabalha com **problemas de decisão**: problemas cuja resposta é só **SIM** ou **NÃO**.

- "Esta fórmula lógica pode ser tornada verdadeira?" → sim ou não.
- "Existe um grupo de no máximo *k* elementos que acerta todos estes conjuntos?" → sim ou não.

Uma **instância** é um caso concreto do problema (uma fórmula específica, uma família de conjuntos específica). Uma instância é chamada de **instância "sim"** quando a resposta para ela é sim, e de **instância "não"** quando a resposta é não.

O enunciado do trabalho trata todos os problemas na versão de decisão.

## 3. A classe P e a classe NP

- **Classe P**: problemas de decisão que podem ser **resolvidos** por algoritmo polinomial. Exemplo: "este número está nesta lista?".
- **Classe NP**: problemas de decisão em que, quando a resposta é SIM, existe uma **prova curta** (chamada **certificado**) que pode ser **conferida** em tempo polinomial. O algoritmo que confere é o **verificador**.

Uma analogia: um Sudoku difícil. **Resolver** pode levar muito tempo. Mas se alguém te entrega o Sudoku preenchido (o certificado), **conferir** se está certo é rápido: basta olhar cada linha, coluna e quadrado.

No nosso trabalho:
- Para 3-SAT, o certificado é uma **atribuição** de verdadeiro/falso às variáveis; o verificador é a função `avaliarFormula`.
- Para Hitting Set, o certificado é o **conjunto H**; o verificador é a função `verificar`. Ela roda em tempo proporcional ao tamanho da instância, então Hitting Set está em NP.

Todo problema em P também está em NP (se você consegue resolver rápido, consegue conferir rápido: é só resolver de novo). A pergunta **"P = NP?"** (será que tudo que é fácil de conferir também é fácil de resolver?) é o problema em aberto mais famoso da computação, e vale um prêmio de um milhão de dólares do Instituto Clay de Matemática.

## 4. Redução polinomial: transformar um problema em outro

Uma **redução polinomial** do problema A para o problema B (escreve-se **A ≤p B**) é um algoritmo *f* que:

1. recebe qualquer instância *x* de A e devolve uma instância *f(x)* de B;
2. roda em tempo polinomial;
3. **preserva a resposta**: *x* é instância "sim" de A **se e somente se** *f(x)* é instância "sim" de B.

```
   instância x de A  ──f (polinomial)──►  instância f(x) de B  ──► algoritmo de B ──► SIM / NÃO
```

Por que isso é útil? Se existisse um algoritmo rápido para B, teríamos um algoritmo rápido para A: transformamos com *f* e resolvemos com o algoritmo de B. Ou seja, **"A ≤p B" significa "B é pelo menos tão difícil quanto A"**.

Dois detalhes que costumam cair em prova:

- O "se e somente se" tem **dois sentidos**, e os dois precisam ser provados:
  - **ida**: se *x* é "sim", então *f(x)* é "sim";
  - **volta**: se *f(x)* é "sim", então *x* é "sim" (equivalentemente: se *x* é "não", *f(x)* é "não").
- A redução **não resolve** o problema A. Ela só transforma a pergunta. A redução do nosso trabalho nem sabe se a fórmula é satisfatível; ela apenas monta a instância de Hitting Set.

O enunciado pede que esses dois sentidos virem **código**: as funções `ida` e `volta`. A `ida` transforma uma solução de A (atribuição) em solução de B (conjunto H), e a `volta` faz o caminho inverso.

Reduções são **transitivas**: se A ≤p B e B ≤p C, então A ≤p C (basta aplicar uma transformação depois da outra; composição de polinômios é polinômio).

## 5. NP-difícil, NP-completo e o Teorema de Cook e Levin

- Um problema B é **NP-difícil** se **todo** problema de NP se reduz a ele.
- Um problema B é **NP-completo** se é NP-difícil **e** está em NP. São os problemas "mais difíceis de NP".

Provar que *todo* problema de NP se reduz a B parece impossível, mas foi feito uma vez: o **Teorema de Cook e Levin** (Stephen Cook em 1971, Leonid Levin em 1973) mostra que o problema da satisfatibilidade (SAT) é NP-completo. A partir daí, a receita para provar que um problema novo B é NP-completo ficou simples:

1. Mostrar que B está em NP (dar um verificador polinomial).
2. Mostrar que um problema **já conhecido** como NP-completo (por exemplo, 3-SAT) se reduz a B.

O passo 2 basta por transitividade: todo problema de NP se reduz a 3-SAT, e 3-SAT se reduz a B, logo todo problema de NP se reduz a B.

Em 1972, Richard Karp usou exatamente esse método para mostrar que 21 problemas clássicos são NP-completos (artigo "Reducibility among Combinatorial Problems"). Um deles se chama HITTING SET, mas é uma **variante**: Karp pede um conjunto W que intersecte cada conjunto da família em **exatamente um** elemento, e prova a NP-completude a partir de Exact Cover. A versão do enunciado (no máximo k elementos e interseção não vazia com cada conjunto) é a do catálogo de Garey e Johnson (problema SP8).

**É exatamente isso que o nosso trabalho faz**: implementa o passo 2 para Hitting Set, partindo de 3-SAT, e testa experimentalmente que a redução está correta.

## 6. O problema de origem: 3-SAT

### Vocabulário de lógica

- **Variável booleana**: uma variável que só pode valer Verdadeiro ou Falso. Escrevemos x1, x2, x3...
- **Literal**: uma variável (x1) ou a negação dela (¬x1, lê-se "não x1"). ¬x1 é verdadeiro exatamente quando x1 é falso.
- **Cláusula**: vários literais ligados por **OU** (∨). Exemplo: (x1 ∨ ¬x2 ∨ x3). Uma cláusula é verdadeira se **pelo menos um** literal for verdadeiro.
- **Forma normal conjuntiva** (em inglês, CNF): várias cláusulas ligadas por **E** (∧). A fórmula é verdadeira se **todas** as cláusulas forem verdadeiras.
- **Atribuição**: escolha de um valor para cada variável.
- Uma fórmula é **satisfatível** se existe alguma atribuição que a torna verdadeira.

### O problema

**3-SAT**: dada uma fórmula em forma normal conjuntiva em que cada cláusula tem **exatamente três literais** (sobre três variáveis distintas, pela convenção do enunciado), ela é satisfatível?

Exemplo usado ao longo deste texto (arquivo `instancias/exemplos/exemplo_da_explicacao.cnf`):

```
φ = (x1 ∨ ¬x2 ∨ x3) ∧ (¬x1 ∨ x2 ∨ x3) ∧ (¬x1 ∨ ¬x2 ∨ ¬x3)
        cláusula C1         cláusula C2          cláusula C3
```

- A atribuição x1 = Falso, x2 = Falso, x3 = Verdadeiro **satisfaz** φ: C1 é verdadeira por causa de ¬x2, C2 por causa de ¬x1 e C3 por causa de ¬x1.
- A atribuição x1 = x2 = x3 = Verdadeiro **não satisfaz** φ: C3 fica (Falso ∨ Falso ∨ Falso).

Com *n* variáveis existem 2ⁿ atribuições. Testar todas é exponencial, e ninguém conhece algoritmo polinomial para 3-SAT. Por outro lado, **conferir** uma atribuição é rápido. Por isso 3-SAT está em NP. O Teorema de Cook e Levin prova que SAT (fórmulas quaisquer) é NP-completo; daí se mostra que 3-SAT também é, reduzindo SAT a 3-SAT (no Cormen, é o Teorema 34.10, que reduz a satisfatibilidade de fórmulas a 3-CNF-SAT).

### Como a fórmula fica no computador (formato DIMACS)

O formato DIMACS é o padrão usado pelos resolvedores de satisfatibilidade e pelas competições da área. A variável x*i* vira o número *i*, a negação ¬x*i* vira −*i*, e cada cláusula termina com 0:

```
p cnf 3 3        ← 3 variáveis, 3 cláusulas
1 -2 3 0         ← (x1 ∨ ¬x2 ∨ x3)
-1 2 3 0         ← (¬x1 ∨ x2 ∨ x3)
-1 -2 -3 0       ← (¬x1 ∨ ¬x2 ∨ ¬x3)
```

## 7. O problema-alvo: Hitting Set

**Hitting Set** (em português, algo como "conjunto que acerta" ou "conjunto de interseção"):

> Dados um universo U = {0, 1, ..., u−1}, uma família F de subconjuntos de U e um número k, existe um conjunto H ⊆ U com **no máximo k** elementos que **intersecta todos** os conjuntos de F?

Dizemos que H **acerta** um conjunto S quando H e S têm pelo menos um elemento em comum.

### Um exemplo do dia a dia

Uma universidade tem vários comitês, cada um formado por alguns professores. A reitoria quer chamar uma reunião com **poucos** professores, mas de forma que **todo comitê tenha pelo menos um representante**. Os professores são o universo, os comitês são a família F, e o grupo chamado é H. A pergunta "dá para fazer isso com no máximo k professores?" é exatamente o Hitting Set.

### Exemplo pequeno

U = {0, 1, 2, 3}, F = { {0, 1}, {2, 3}, {0, 2} }, k = 2.
- H = {0, 2} é solução: acerta {0,1} (pelo 0), {2,3} (pelo 2) e {0,2}.
- H = {1, 3} **não** é solução: não acerta {0, 2}.
- H = {0, 1, 2} acerta tudo, mas tem 3 elementos e passa do limite k = 2.

### Relação com Vertex Cover

Se todos os conjuntos de F têm exatamente 2 elementos, cada conjunto é como uma aresta de um grafo, e Hitting Set vira o problema **Vertex Cover** (cobertura de vértices: escolher no máximo k vértices que tocam todas as arestas). Por isso Hitting Set é uma **generalização** do Vertex Cover. A nossa redução usa a mesma ideia da redução clássica 3-SAT ≤p Vertex Cover dos livros, só que mais simples, porque em Hitting Set uma cláusula pode virar diretamente um conjunto de 3 elementos.

### Formato no programa (Anexo A do enunciado)

- Instância: `(u, familia, k)`, em que `familia` é uma lista de listas de elementos.
- Solução: uma lista de elementos (o conjunto H).

## 8. A redução 3-SAT para Hitting Set, passo a passo

A ideia central: **escolher um elemento em H = escolher que um literal é verdadeiro**.

Dada a fórmula φ com variáveis x1, ..., xn e cláusulas C1, ..., Cm, seja **V′** o conjunto das variáveis que **aparecem** em alguma cláusula e **n′ = |V′|**. Quando todas as variáveis aparecem (o caso de quase todas as fórmulas deste trabalho), n′ = n. O motivo de separar n′ de n está no fim desta seção ("Quanto custa a redução"). Construímos:

**Passo 1 — Universo: um elemento para cada literal.** São 2n elementos:

| literal | x1 | ¬x1 | x2 | ¬x2 | x3 | ¬x3 | ... | x*i* | ¬x*i* |
|---|---|---|---|---|---|---|---|---|---|
| elemento | 0 | 1 | 2 | 3 | 4 | 5 | ... | 2(*i*−1) | 2(*i*−1)+1 |

Literais positivos viram números pares; negativos, números ímpares.

**Passo 2 — Um conjunto por variável (a "peça" de variável):** para cada x*i* de V′, o conjunto {x*i*, ¬x*i*}. Para acertá-lo, H tem que escolher x*i* ou ¬x*i*: isso representa **decidir o valor da variável**.

**Passo 3 — Um conjunto por cláusula (a "peça" de cláusula):** para cada cláusula (ℓ1 ∨ ℓ2 ∨ ℓ3), o conjunto {ℓ1, ℓ2, ℓ3}. Para acertá-lo, H precisa conter algum literal da cláusula: isso representa **a cláusula ter um literal verdadeiro**.

**Passo 4 — O orçamento:** k = n′.

Esse último passo é o mais importante. Os n′ conjuntos de variável **não têm elementos em comum** entre si, então qualquer H que acerte todos eles já gasta pelo menos n′ elementos. Com o limite k = n′, H fica obrigado a pegar **exatamente um** elemento de cada par, e nenhum outro: x*i* **ou** ¬x*i*, nunca os dois. Isso impede a "trapaça" de deixar uma variável verdadeira e falsa ao mesmo tempo.

### Aplicando ao exemplo

φ = (x1 ∨ ¬x2 ∨ x3) ∧ (¬x1 ∨ x2 ∨ x3) ∧ (¬x1 ∨ ¬x2 ∨ ¬x3), com n = 3 e m = 3.

```
Universo:  x1=0  ¬x1=1  x2=2  ¬x2=3  x3=4  ¬x3=5          u = 6

Família:
  {0, 1}       ← variável x1
  {2, 3}       ← variável x2
  {4, 5}       ← variável x3
  {0, 3, 4}    ← C1 = (x1 ∨ ¬x2 ∨ x3)
  {1, 2, 4}    ← C2 = (¬x1 ∨ x2 ∨ x3)
  {1, 3, 5}    ← C3 = (¬x1 ∨ ¬x2 ∨ ¬x3)

k = 3
```

Essa é exatamente a saída do programa: `reduzir` devolve
`(6, [[0, 1], [2, 3], [4, 5], [0, 3, 4], [1, 2, 4], [1, 3, 5]], 3)`.

- **Ida no exemplo**: a atribuição x1 = F, x2 = F, x3 = V escolhe os literais verdadeiros ¬x1, ¬x2, x3, ou seja, H = {1, 3, 4}. Conferindo: {0,1}∋1, {2,3}∋3, {4,5}∋4, {0,3,4}∋3, {1,2,4}∋1, {1,3,5}∋1. Tudo acertado, e |H| = 3 = k.
- **Uma atribuição que não satisfaz** (todas verdadeiras) dá H = {0, 2, 4}, que **não** acerta {1, 3, 5}, o conjunto da cláusula C3, justamente a que ficou falsa.
- **Volta no exemplo**: o resolvedor do programa encontra H = {1, 3, 4}, a mesma solução da ida. Para mostrar que a volta funciona com **qualquer** solução, tomemos outra solução válida, H = {0, 2, 5} (ela acerta {0,1}, {2,3}, {4,5}, {0,3,4} pelo 0, {1,2,4} pelo 2 e {1,3,5} pelo 5). A volta lê: 0 = x1 está em H, logo x1 = V; 2 = x2 está em H, logo x2 = V; 4 = x3 não está em H, logo x3 = F. Conferindo em φ: C1 por x1, C2 por x2, C3 por ¬x3. Satisfeita.

### Por que o orçamento k = n′ é indispensável

Sem limite, H = {0, 1, 2, 3, 4, 5} (todos os elementos) acertaria todos os conjuntos de **qualquer** fórmula, inclusive das insatisfatíveis, e a redução estaria errada. É o limite k = n′ (aqui, n′ = n = 3) que obriga H a representar uma atribuição de verdade. (O programa confirma: `verificar` rejeita esse H porque ele tem 6 elementos e k = 3.)

### Por que os conjuntos de variável são indispensáveis

Sem eles, a solução poderia não escolher nada sobre alguma variável e escolher x1 e ¬x1 ao mesmo tempo para acertar cláusulas diferentes. Os pares, junto com k = n′, garantem uma escolha **completa** (toda variável que aparece recebe valor) e **consistente** (nenhuma variável recebe dois valores).

### Quanto custa a redução

- u = 2n (é só um número na instância: os elementos não são listados um a um);
- n′ + m conjuntos;
- 2n′ + 3m números escritos no total, com n′ ≤ 3m.

Ela é calculada com uma passada pelas cláusulas para achar V′, um laço sobre V′ e outro sobre as cláusulas. Como V′ é ordenado, o tempo é **O(m log m)**, que é polinomial (sem a ordenação seria linear).

**Por que pares só para as variáveis que aparecem.** O formato DIMACS permite declarar mais variáveis do que as usadas, por exemplo `p cnf 1000000 1` com a única cláusula `1 2 3 0`. Escrever o número 1000000 custa só cerca de 20 bits. Se a redução criasse um par para cada variável declarada, a saída teria dois milhões de números, isto é, tamanho **exponencial** no tamanho da entrada, e a redução não seria polinomial (o Cormen, seção 34.1, mede o tempo pelo tamanho da codificação em bits). Com pares só para V′, a saída do exemplo tem 4 conjuntos e k = 3. As variáveis fora de V′ não aparecem em nenhuma cláusula, então qualquer valor serve para elas, e a resposta não muda. A seção 13.4 detalha a conta de bits; o harness confere esse caso (`checagensDoLeitorEDaReducao` e o exemplo `variaveis_nao_usadas.cnf`).

## 9. A prova de que a redução está correta

Queremos provar: **φ é satisfatível ⇔ (U, F, k) tem um hitting set de tamanho no máximo k.**

### Sentido de ida (⇒): fórmula satisfatível implica instância "sim"

Seja *a* uma atribuição que satisfaz φ. Defina H = { o elemento do literal verdadeiro de cada variável de V′ }, ou seja, para cada *i* em V′, coloque x*i* em H se *a*(x*i*) = V e ¬x*i* se *a*(x*i*) = F.

- |H| = n′ = k, pois escolhemos um elemento por variável de V′.
- Cada conjunto de variável {x*i*, ¬x*i*} é acertado, pois um dos dois está em H.
- Cada conjunto de cláusula {ℓ1, ℓ2, ℓ3} é acertado: como *a* satisfaz φ, algum ℓ*j* é verdadeiro; a variável de ℓ*j* aparece na cláusula, logo está em V′, e por construção o elemento de todo literal verdadeiro de V′ está em H.

Logo H é solução. **Essa prova é exatamente o que a função `ida` faz.**

### Sentido de volta (⇐): instância "sim" implica fórmula satisfatível

Seja H uma solução qualquer, com |H| ≤ n′, que acerta todos os conjuntos.

1. H acerta os n′ conjuntos de variável, que são disjuntos. Então H tem pelo menos um elemento de cada um, ou seja, pelo menos n′ elementos distintos. Como |H| ≤ n′, H tem **exatamente um** elemento de cada par e nenhum outro.
2. Defina a atribuição: x*i* = V se o elemento de x*i* está em H; x*i* = F caso contrário. Para *i* em V′, pelo item 1, "x*i* = F" significa que é ¬x*i* que está em H. Assim, **para as variáveis de V′, um literal está em H exatamente quando ele é verdadeiro**. As variáveis fora de V′ ficam com F, o que não afeta nenhuma cláusula.
3. Cada conjunto de cláusula é acertado por H, então algum literal da cláusula está em H; a variável dele está em V′, logo, pelo item 2, o literal é verdadeiro, e a cláusula é satisfeita. Isso vale para todas as cláusulas, então φ é satisfeita.

**Essa prova é exatamente o que a função `volta` faz.** Repare que ela funciona para **qualquer** solução H, não só para a que a `ida` produziria. Por isso os testes aplicam a volta às soluções encontradas por dois resolvedores diferentes.

### Equivalentemente, o caso "não"

O sentido de volta também diz: se φ é **insatisfatível**, então a instância **não** tem solução (porque, se tivesse, a volta produziria uma atribuição que satisfaz φ, o que é impossível). Os testes conferem isso com fórmulas insatisfatíveis: o resolvedor de Hitting Set tem de responder "não".

## 10. Conclusão: Hitting Set é NP-completo

1. **Hitting Set está em NP**: o certificado é o conjunto H, e a função `verificar` confere em tempo polinomial (percorre cada conjunto uma vez).
2. **Hitting Set é NP-difícil**: 3-SAT é NP-completo e 3-SAT ≤p Hitting Set (seções 8 e 9).

Logo, Hitting Set é **NP-completo**. Isso concorda com o catálogo de Garey e Johnson (1979), em que Hitting Set aparece como o problema NP-completo SP8 (a variante de Karp, com interseção de exatamente um elemento, foi comentada na seção 5).

Observação para a prova: o mesmo raciocínio mostra que Hitting Set continua NP-completo **mesmo quando todos os conjuntos têm no máximo 3 elementos** (que é o caso das instâncias que geramos). Já com conjuntos de no máximo 2 elementos ele vira Vertex Cover, que também é NP-completo.

## 11. O código, arquivo por arquivo

```
Trabalho_APA/
├── sat3.py           ← leitura/escrita de fórmulas e o avaliador independente
├── hitting_set.py    ← A REDUÇÃO: reduzir, verificar, ida, volta
├── oraculos.py       ← resolvedores exatos usados só nos testes (os "juízes")
├── gerador.py        ← gera fórmulas 3-SAT aleatórias
├── testes.py         ← harness: roda o protocolo da seção 4.2 do enunciado
├── experimentos.py   ← reproduz os números da seção 12 (exatidão do resolvedor e tempos)
├── instancias/
│   ├── exemplos/     ← exemplo deste texto, exemplo do Cormen, uma insatisfatível garantida
│   │                   e uma fórmula com variáveis declaradas e não usadas
│   └── aleatorias/   ← fórmulas geradas a cada execução dos testes
├── resultados/       ← tabela de resultados (CSV e Markdown)
├── requirements.txt  ← bibliotecas opcionais dos oráculos
├── README.md         ← como rodar
└── EXPLICACAO.md     ← este arquivo
```

**Separação importante exigida pelo enunciado**: a redução e as traduções (`reduzir`, `verificar`, `ida`, `volta`, `carregarInstancia`, `avaliarFormula`) **não usam nenhuma biblioteca externa**; são Python puro escrito pela dupla. Bibliotecas externas (PySAT e OR-Tools) aparecem **apenas** em `oraculos.py`, que serve para testar.

### 11.1 `sat3.py`

- **`carregarInstancia(arquivo)`**: lê o arquivo linha por linha.
  - Ignora linhas que começam com `c` (comentários). Ao encontrar uma linha `%` (final usado pelos arquivos da SATLIB, seguido de uma linha `0`), para de ler.
  - Na linha `p cnf n m`, guarda n e o número de cláusulas declarado. Exige que essa linha apareça uma única vez, antes das cláusulas, com dois inteiros não negativos.
  - Nas outras linhas, junta os números até encontrar um `0`, que fecha a cláusula. (Por isso uma cláusula pode ocupar mais de uma linha, e uma linha pode ter mais de uma cláusula.) Um token que não é número gera um erro com o número da linha.
  - No final, confere que cada cláusula tem 3 literais distintos com variáveis entre 1 e n, e que a quantidade bate com o cabeçalho. Se algo estiver errado, avisa com uma mensagem clara em vez de gerar uma redução errada. O harness testa todos esses casos.
  - O parâmetro `estrito` escolhe a definição de 3-CNF. Com `estrito=True` (o padrão), vale a convenção do enunciado: três variáveis **distintas**. Com `estrito=False`, vale a definição do Cormen (seção 34.4): três **literais** distintos, o que aceita cláusulas como (x1 ∨ ¬x1 ∨ ¬x2). Veja a seção 13 deste texto.
  - Devolve `(n, clausulas)`, por exemplo `(3, [[1, -2, 3], [-1, 2, 3], [-1, -2, -3]])`.
  - Também existe o nome com acento `carregarInstância`, igual ao do enunciado (Python aceita acentos em nomes).
- **`salvarInstancia`**: o contrário; grava no formato DIMACS (usado pelo gerador).
- **`valorDoLiteral(literal, atribuicao)`**: se o literal é +i, devolve o valor de x*i*; se é −i, devolve o contrário.
- **`avaliarFormula(n, clausulas, atribuicao)`**: o **avaliador independente** pedido no passo 6 do enunciado. Ele aplica a definição diretamente: a fórmula é verdadeira se **todas** (`all`) as cláusulas têm **algum** (`any`) literal verdadeiro. Também exige que todas as n variáveis tenham valor. Ele não usa nada da redução, então serve de juiz imparcial para a `volta`.

### 11.2 `hitting_set.py` (o coração do trabalho)

- **`elementoDoLiteral(literal)`**: aplica a tabela do passo 1. Para +i devolve 2(i−1); para −i devolve 2(i−1)+1.
- **`variaveisUsadas(clausulas)`**: devolve V′, as variáveis que aparecem em alguma cláusula, em ordem crescente.
- **`reduzir(instancia)`**:
  1. `u = 2 * n`.
  2. Laço sobre V′: acrescenta `[elementoDoLiteral(+i), elementoDoLiteral(-i)]`.
  3. Laço sobre as cláusulas: acrescenta a lista dos elementos dos três literais.
  4. `k = len(V′)`.
  5. Devolve `(u, familia, k)`.
  A ordem importa só para leitura: os n′ primeiros conjuntos são de variável e os m seguintes, de cláusula.
- **`verificar(instancia, solucao)`**: o verificador polinomial (o "algoritmo de verificação" da seção 34.2 do Cormen). Confere três coisas:
  (a) a solução é uma lista, tupla ou conjunto com **no máximo k itens**, e isso é conferido **antes** de percorrê-la; (b) todo elemento é um número inteiro dentro do universo, **sem repetição**; (c) todo conjunto da família tem algum elemento de H. Para (c), transformamos a solução em um `set` do Python, que responde "este elemento está aqui?" em tempo constante. Esta função é genérica: serve para qualquer instância de Hitting Set.
  Por que conferir o tamanho primeiro e rejeitar repetições? Porque o livro exige que o verificador rode em tempo polinomial no tamanho da **instância** e que **nenhum** certificado errado consiga enganá-lo. Assim, um certificado gigante é rejeitado na hora, e uma lista como `[0, 0, 2]` não consegue "disfarçar" seu tamanho.
- **`ida(n, clausulas, instancia, atribuicao)`**: para cada variável de V′, pega o literal que ficou verdadeiro (`+i` se verdadeira, `-i` se falsa) e coloca o elemento dele em H. É a prova do sentido de ida, virando código.
- **`volta(n, clausulas, instancia, solucao)`**: devolve o dicionário `{i: (elemento de x_i está em H)}` para i de 1 a n (a atribuição cobre todas as variáveis; as que estão fora de V′ ficam Falso). É a prova do sentido de volta, virando código. Ela é correta para qualquer solução válida, pelo argumento da seção 9.

A `ida` usa `clausulas` para saber quem é V′. O parâmetro `instancia` de `ida` e `volta`, e `clausulas` na `volta`, não são necessários para a nossa construção, mas estão lá porque o enunciado fixa essa assinatura para todas as duplas.

### 11.3 `oraculos.py` (os juízes)

- **`resolverSAT(n, clausulas)`**: usa o resolvedor **Glucose 4** da biblioteca **PySAT**. O resolvedor devolve um "modelo" como `[1, -2, 3]` (positivo = verdadeiro), que convertemos para o dicionário de atribuição. A PySAT é obrigatória para rodar os testes; se ela faltar, o programa para com uma mensagem dizendo como instalar.
- **`resolverHittingSet(instancia)`**: **busca própria com poda** (o enunciado sugere essa opção).
  Funciona assim:
  - Se todos os conjuntos já foram acertados, achou a solução.
  - Se o orçamento acabou e ainda falta acertar algum conjunto, este caminho falhou.
  - Senão, pega o **menor** conjunto S ainda não acertado. Toda solução precisa conter algum elemento de S, então tentamos cada elemento de S, gastando 1 do orçamento, e continuamos recursivamente (isso se chama **ramificação**, e o conjunto de tentativas forma uma **árvore de busca**).
  - **Poda**: antes de ramificar, contamos quantos conjuntos não acertados são disjuntos entre si. Cada um deles exige um elemento diferente; se forem mais do que o orçamento restante, desistimos do ramo sem explorá-lo.
  - Com conjuntos de no máximo 3 elementos e orçamento k, a árvore tem no máximo 3ᵏ folhas: é um algoritmo **exponencial**, como esperado para um problema NP-completo.
  - Ponto importante para a honestidade do teste: **esse resolvedor não sabe que a instância veio de uma fórmula**. Ele trata a entrada como um Hitting Set qualquer.
- **`resolverHittingSetCPSAT(instancia)`**: segunda opinião com o **OR-Tools CP-SAT** (do Google). O modelo tem uma variável 0/1 para cada elemento (1 significa "está em H"), a restrição "soma das variáveis de cada conjunto ≥ 1" e a restrição "soma de todas ≤ k". Se a biblioteca não estiver instalada, é simplesmente pulada.

### 11.4 `gerador.py`

Gera fórmulas aleatórias no **modelo uniforme**: para cada cláusula, sorteia 3 variáveis distintas e, para cada uma, joga uma "moeda" para decidir se aparece negada. Usamos `random.Random(semente)` para que o mesmo conjunto de testes possa ser reproduzido.

**Fato usado na escolha dos tamanhos (transição de fase):** em fórmulas 3-SAT aleatórias, quando a razão m/n (cláusulas por variável) passa de aproximadamente **4,26**, as fórmulas quase sempre ficam insatisfatíveis; bem abaixo disso, quase sempre são satisfatíveis; perto de 4,26 ficam as mais difíceis. Por isso os testes usam razões de 2 a 10, garantindo que apareçam respostas "sim" **e** "não".

### 11.5 `testes.py` (o harness)

1. Roda checagens do próprio `verificar` com soluções certas e erradas (orçamento estourado, conjunto não acertado, elemento fora do universo, elemento que não é inteiro, elemento repetido, texto no lugar de lista, certificado com um milhão de itens). Um verificador que aceita tudo faria os outros testes passarem por engano; essas checagens descartam essa possibilidade.
   Também roda checagens do leitor (arquivo válido, cláusula em várias linhas, final no estilo SATLIB, e arquivos malformados que precisam ser recusados) e confere que `reduzir` com um milhão de variáveis declaradas e só três usadas gera apenas 4 conjuntos e k = 3.
2. Junta as fórmulas de `instancias/exemplos/` (o exemplo deste texto, uma fórmula insatisfatível garantida, o exemplo de 3-CNF do próprio Cormen e uma fórmula com variáveis declaradas e não usadas) com 20 fórmulas aleatórias novas (gravadas em `instancias/aleatorias/`). As fórmulas são lidas com `estrito=False`, para aceitar também o exemplo do livro.
3. Para cada fórmula, executa os seis passos da seção 4.2 do enunciado:

| Passo do enunciado | O que o código faz | Coluna da tabela |
|---|---|---|
| 1. Classificar φ | `resolverSAT` | `φ SAT?` |
| 2. Reduzir | `reduzir`, conferindo que u = 2n, que há n′ + m conjuntos com 2n′ + 3m elementos listados e que k = n′ | `u`, `|F|`, `k`, `tam` |
| 3. Resolver I exatamente | `resolverHittingSet` (e CP-SAT) | `HS sim?`, `CP-SAT` |
| 4. Equivalência | resposta do alvo == resposta do oráculo de satisfatibilidade | `equiv` |
| 5. Ida | `verificar(I, ida(atribuição))` | `ida` |
| 6. Volta | `verificar(solução)` e `avaliarFormula(volta(solução))`, para cada solução encontrada (uma solução inválida de qualquer resolvedor reprova o teste) | `volta` |

4. Grava a tabela em `resultados/resultados.csv` e `resultados/resultados.md` e termina com código 0 se tudo passou (ou 1 se algo falhou).

## 12. Os testes: o que eles provam e como ler o resultado

Resultado de uma execução (`python testes.py`, semente 2026):

- 24 fórmulas: 4 exemplos fixos + 20 aleatórias;
- 17 satisfatíveis e 7 insatisfatíveis;
- **24 de 24 passaram em todas as checagens**: tamanho da instância, equivalência, ida e volta, com os dois resolvedores de Hitting Set concordando, além das checagens do verificador e do leitor.

Além do harness, o arquivo `experimentos.py` confere que a própria busca com poda é exata (`python experimentos.py`, semente 2026): em 3.000 instâncias genéricas de Hitting Set sorteadas (não vindas da redução, com conjuntos de 1 a 5 elementos), ela concordou em **todas** com uma força bruta que testa todos os subconjuntos. Isso importa porque o harness confia nesse resolvedor como juiz: um juiz errado poderia esconder um erro da redução.

Como ler cada linha da tabela:
- `equiv = sim` quer dizer que o resolvedor de Hitting Set (e o CP-SAT) deu a mesma resposta que o resolvedor de satisfatibilidade.
- `ida = n/a` e `volta = n/a` aparecem nas fórmulas insatisfatíveis: não existe atribuição nem solução para traduzir. O que se testa nelas é a equivalência: o alvo tem de dizer "não".

**Atenção ao que os testes provam e ao que não provam.** Testes não substituem a prova matemática da seção 9: eles conferem que a **implementação** está de acordo com a prova em muitos casos concretos. Se houvesse um erro de programação (por exemplo, trocar par por ímpar em `elementoDoLiteral`), os testes de equivalência, ida e volta acusariam.

### Até onde dá para ir (o gargalo é o resolvedor do alvo)

O enunciado avisa que o tamanho máximo viável é limitado pelo resolvedor do problema-alvo. O experimento 2 de `experimentos.py` mede a busca própria com 5 fórmulas aleatórias de razão 4,3 para cada tamanho (semente 2026; os tempos variam com a máquina):

| n (variáveis) | m (cláusulas) | tempo mínimo | tempo médio | tempo máximo | satisfatíveis |
|---|---|---|---|---|---|
| 20 | 86 | 0,016 segundo | 0,041 segundo | 0,064 segundo | 2 de 5 |
| 30 | 129 | 0,030 segundo | 1,6 segundo | 2,6 segundos | 3 de 5 |

A variação é grande: com o mesmo n, uma fórmula pode levar dezenas de vezes mais que outra. Para n = 40, rode `python experimentos.py --tamanhos 40 --repeticoes 3`; numa medição isolada anterior, uma fórmula insatisfatível levou cerca de um minuto.

Já a **redução** leva microssegundos em todos esses casos. Isso ilustra a seção 1: transformar é polinomial e barato; **resolver** com a nossa busca é exponencial no pior caso (a árvore de busca cresce como 3ᵏ), tanto para achar um "sim" quanto para concluir "não". Para concluir "não", em geral a busca precisa esgotar a árvore (a poda corta parte dela). Por isso o conjunto padrão de testes usa até 14 variáveis.

Há uma ideia teórica relacionada, mas diferente, na seção 34.2 do Cormen: a classe **co-NP**. Ela fala de **verificação**, não de busca. Uma resposta "sim" tem certificado curto (o próprio H, conferido por `verificar` em microssegundos). Para a resposta "não" de um problema NP-completo, não se conhece certificado curto; existir um equivale a NP = co-NP, que é uma pergunta em aberto. Isso não diz quanto tempo um resolvedor leva: diz só que, sem um certificado curto, quem recebe um "não" não tem como conferi-lo rapidamente.

## 13. O trabalho à luz do livro do Cormen

Esta seção liga cada parte do trabalho ao livro *Introduction to Algorithms* (Cormen, Leiserson, Rivest e Stein, 3ª edição, capítulos 34 e 35). As páginas são as da edição em inglês.

### 13.1 O método de cinco passos (Lema 34.8, página 1078)

O livro mostra que, se um problema NP-completo L′ se reduz a L, então L é NP-difícil (Lema 34.8). Daí tira um método de cinco passos. Este trabalho segue exatamente esse método:

| Passo do Cormen | Neste trabalho |
|---|---|
| 1. Provar que L está em NP | `verificar` é o verificador polinomial (seção 10) |
| 2. Escolher um problema NP-completo conhecido L′ | 3-CNF-SAT (Teorema 34.10 do livro) |
| 3. Descrever o algoritmo que calcula a função f | `reduzir` (seção 8) |
| 4. Provar que x ∈ L′ se e somente se f(x) ∈ L | sentidos de ida e de volta (seção 9), que viraram as funções `ida` e `volta` |
| 5. Provar que f roda em tempo polinomial | tempo O(m log m), mais a análise de tamanho em bits da seção 13.4 |

### 13.2 O harness é a Figura 34.5 (Lema 34.3, página 1068)

O Lema 34.3 diz: se L1 ≤p L2 e L2 tem algoritmo polinomial, então L1 também tem. A prova monta um algoritmo A1 que primeiro aplica a redução F e depois chama o algoritmo A2 de L2. O nosso harness faz exatamente isso, só que com um A2 exponencial: `reduzir` faz o papel de F e `resolverHittingSet` faz o papel de A2. O passo 4 dos testes confere que A1 (isto é, reduzir e depois resolver o Hitting Set) dá a mesma resposta que um resolvedor de satisfatibilidade.

### 13.3 O verificador (seção 34.2, página 1063)

O livro define um **algoritmo de verificação** como um algoritmo A(x, y) de dois argumentos: x é a instância e y é o certificado. Dois pontos da definição viraram código:

- **Nenhum certificado pode enganar o verificador quando a resposta é "não".** Por isso `verificar` rejeita listas com elementos repetidos, elementos fora do universo e qualquer coisa que não seja uma coleção de inteiros. Os testes tentam enganá-lo de várias formas.
- **O verificador precisa ser polinomial no tamanho da instância.** Por isso `verificar` olha o tamanho do certificado **antes** de percorrê-lo: um certificado com um milhão de itens é rejeitado sem ser lido.

### 13.4 Tamanho da entrada e codificação (seção 34.1, páginas 1055 e 1056)

O livro insiste que "tempo polinomial" é medido em função do **tamanho da codificação** da entrada (em bits), e não de um número qualquer. Para a nossa redução:

- A entrada φ tem o número n (cerca de log₂ n bits) e 3m literais; o literal ±i ocupa cerca de log₂ i bits. Chamemos de L a soma dos bits dos 3m literais: a entrada tem cerca de log₂ n + L bits.
- A saída tem o número u = 2n (cerca de log₂ n + 1 bits), o número k ≤ 3m e 2n′ + 3m elementos. O elemento de ±i é 2(i − 1) ou 2(i − 1) + 1, que ocupa no máximo os bits de i mais um. Os 3m elementos de cláusula somam no máximo L + 3m bits, e os 2n′ elementos de pares somam no máximo 2(L + n′) bits, porque cada variável de V′ aparece em algum literal. Como n′ ≤ 3m ≤ L, a saída tem no máximo cerca de log₂ n + 6L bits.

Logo a saída tem tamanho **linear** no tamanho da entrada, para **qualquer** entrada, inclusive com variáveis declaradas e não usadas. O harness confere as contagens em cada fórmula (coluna `tam`).

Esse é o motivo de a redução criar pares só para as variáveis de V′ (seção 8). Se ela criasse um par para cada variável declarada, o arquivo `p cnf 1000000 1` / `1 2 3 0`, de cerca de 200 bits, viraria uma instância com dois milhões de números: a saída seria exponencial na entrada. O número u = 2n continua na instância, mas é um único número, e os elementos que não aparecem em nenhum conjunto não são listados.

### 13.5 A definição de 3-CNF do livro (seção 34.4, página 1082)

O Cormen define 3-CNF como "cada cláusula tem exatamente três literais **distintos**". O exemplo do próprio livro, (x1 ∨ ¬x1 ∨ ¬x2) ∧ (x3 ∨ x2 ∨ x4) ∧ (¬x1 ∨ ¬x3 ∨ ¬x4), tem uma cláusula com x1 e ¬x1. O enunciado é mais rígido: exige três **variáveis** distintas.

A redução funciona nos dois casos. Uma cláusula com x1 e ¬x1 vira um conjunto que contém os dois elementos. Como H sempre escolhe um deles, esse conjunto é sempre acertado, assim como a cláusula é sempre verdadeira. Por isso `carregarInstancia` tem o parâmetro `estrito`, e o exemplo do livro está em `instancias/exemplos/cormen_3cnf_secao_34_4.cnf`, testado junto com os outros.

### 13.6 Duas observações do livro sobre reduções (seção 34.5.1, depois do Teorema 34.11)

Ao reduzir 3-CNF-SAT para CLIQUE, o livro faz duas observações que valem igualmente para nós:

- **A redução usa a instância, não a solução.** Ela não pode depender de saber se a fórmula é satisfatível, pois não sabemos decidir isso em tempo polinomial. A nossa `reduzir` só olha para as cláusulas.
- **Reduzir para instâncias com estrutura especial basta.** As instâncias que geramos são especiais: pares disjuntos mais conjuntos de 3 elementos. Isso prova que o Hitting Set é difícil já nesse caso restrito e, portanto, também no caso geral (um algoritmo rápido para o caso geral resolveria o caso restrito). O contrário (partir de fórmulas especiais) não serviria, porque essas fórmulas especiais poderiam ser fáceis.

### 13.7 Por que 3 literais e não 2 (exercício 34.4-7, página 1086)

O livro pede para mostrar que 2-CNF-SAT (dois literais por cláusula) está em **P**: dá para resolver em tempo polinomial com um grafo dirigido de implicações. Logo, reduzir 2-SAT para Hitting Set não provaria nada sobre a dificuldade do Hitting Set. É preciso partir de um problema reconhecidamente difícil, e 3-SAT é o menor caso que o livro prova ser NP-completo (Teorema 34.10).

### 13.8 Cobertura por conjuntos e por que não usamos o algoritmo guloso (seção 35.3)

O livro apresenta o problema de **cobertura por conjuntos** e mostra que sua versão de decisão é NP-completa (exercício 35.3-2). Hitting Set é o mesmo problema com os papéis trocados (problema **dual**): cada elemento "cobre" os conjuntos da família que o contêm.

O livro dá um algoritmo guloso polinomial para esse problema (`GREEDY-SET-COVER`), com garantia de aproximação (Teorema 35.4). Ele **não** serve como resolvedor nos nossos testes, porque não é exato: pode devolver um H maior que o necessário e, com isso, responder "não" para uma instância "sim". O protocolo do enunciado pede um resolvedor **exato**, e para isso não se conhece algoritmo polinomial. Por isso usamos a busca com poda, que é exponencial no pior caso. É a mensagem do capítulo 35: algoritmos polinomiais aproximados existem para alguns problemas NP-difíceis, mas a resposta exata continua cara.

## 14. Perguntas que o professor pode fazer

**Por que reduzir de 3-SAT e não do contrário?**
Para mostrar que Hitting Set é difícil, reduzimos um problema **já sabidamente difícil** (3-SAT) **para** ele. Reduzir Hitting Set para 3-SAT mostraria só que Hitting Set não é mais difícil que 3-SAT (o que já sabemos, pois ele está em NP).

**A redução resolve 3-SAT?**
Não. Ela só transforma a instância, em tempo polinomial (O(m log m)), sem saber a resposta.

**Por que k = n′ e não outro valor?**
Com k < n′ é impossível acertar os n′ pares disjuntos, e toda instância seria "não". Com k > n′, a solução poderia pegar x*i* e ¬x*i* juntos, e uma fórmula insatisfatível poderia virar instância "sim". Apenas k = n′ força exatamente uma escolha por variável.

**E se uma variável não aparece em nenhuma cláusula?**
Ela não ganha par e não consome orçamento: k conta só as variáveis que aparecem. Qualquer valor serve para ela (a `volta` dá Falso). Se ela ganhasse par, a redução continuaria correta, mas a saída deixaria de ser polinomial quando o cabeçalho declara muitas variáveis (seções 8 e 13.4).

**Por que os oráculos de teste usam bibliotecas externas, se o enunciado pede código enxuto?**
O enunciado permite bibliotecas externas **só** nos oráculos, e é só lá que elas aparecem: PySAT para classificar a fórmula e, opcionalmente, OR-Tools como segunda opinião. A redução, o verificador, a ida, a volta e o avaliador são Python puro. O resolvedor principal de Hitting Set é uma busca própria, com cerca de 30 linhas.

**E se a mesma cláusula aparecer duas vezes?**
O conjunto aparece duas vezes na família. Isso não muda nada: acertar uma cópia é acertar a outra.

**Por que a `volta` não precisa de nenhum resolvedor?**
Porque a prova do sentido de volta é **construtiva**: ela diz exatamente como ler a atribuição a partir de H (x*i* verdadeira se e somente se o elemento de x*i* está em H).

**Qual a complexidade de cada função?**
`reduzir`: O(m log m) (linear sem a ordenação de V′). `verificar`: O(k + tamanho total da família); um certificado com mais de k itens é rejeitado em O(1). `ida`: O(n). `volta`: O(n + |H|). `avaliarFormula`: O(n + m). Os resolvedores dos oráculos são exponenciais no pior caso.

**Qual a relação com Vertex Cover?**
Vertex Cover é o caso particular de Hitting Set com conjuntos de 2 elementos. A redução clássica 3-SAT ≤p Vertex Cover usa arestas para as variáveis e triângulos para as cláusulas; a nossa troca cada triângulo por um único conjunto de 3 elementos, o que dispensa as arestas que ligam o triângulo aos literais e deixa k = n′ em vez de n + 2m.

## 15. Glossário

- **Algoritmo polinomial**: número de passos limitado por uma potência do tamanho da entrada.
- **Atribuição**: valor Verdadeiro ou Falso para cada variável.
- **Certificado**: prova curta de que a resposta é "sim" (por exemplo, a atribuição, ou o conjunto H).
- **Cláusula**: literais ligados por OU.
- **DIMACS**: formato de arquivo padrão para fórmulas em forma normal conjuntiva.
- **Forma normal conjuntiva**: cláusulas ligadas por E.
- **Hitting Set**: escolher no máximo k elementos que intersectam todos os conjuntos de uma família.
- **Instância**: um caso concreto de um problema.
- **Literal**: uma variável ou sua negação.
- **NP**: problemas de decisão com verificador polinomial para a resposta "sim".
- **NP-completo**: está em NP e todo problema de NP se reduz a ele.
- **NP-difícil**: todo problema de NP se reduz a ele (não precisa estar em NP).
- **Oráculo**: neste trabalho, um resolvedor exato usado como juiz nos testes.
- **P**: problemas de decisão resolvíveis em tempo polinomial.
- **Poda**: cortar um ramo da busca quando já se sabe que ele não pode dar certo.
- **Redução polinomial (A ≤p B)**: transformação polinomial de instâncias de A em instâncias de B que preserva a resposta.
- **Satisfatível**: fórmula para a qual existe atribuição que a torna verdadeira.
- **Verificador**: algoritmo que confere um certificado.

## 16. Referências

### Livros (os sugeridos pelo enunciado)

- T. H. Cormen, C. E. Leiserson, R. L. Rivest, C. Stein. *Introduction to Algorithms*, 3ª edição, MIT Press, 2009 (em português, *Algoritmos: teoria e prática*). Usado em todo este trabalho (veja a seção 13), em especial:
  - seção 34.1, "Polynomial time" (codificação e tamanho da entrada);
  - seção 34.2, "Polynomial-time verification" (algoritmo de verificação, certificado, co-NP);
  - seção 34.3, "NP-completeness and reducibility" (Lema 34.3 e Figura 34.5);
  - seção 34.4, "NP-completeness proofs" (Lema 34.8, método de cinco passos, definição de 3-CNF, Teorema 34.10, exercício 34.4-7);
  - seção 34.5, "NP-complete problems" (3-CNF-SAT para CLIQUE e Vertex Cover, observações após o Teorema 34.11);
  - seção 35.3, "The set-covering problem" (cobertura por conjuntos, o dual do Hitting Set, e por que o guloso não é exato).
- M. Sipser. *Introdução à Teoria da Computação*. Capítulo 7, "Complexidade de tempo". Teorema de Cook e Levin e reduções a partir de 3-SAT.
- J. Kleinberg, É. Tardos. *Algorithm Design*. Capítulo 8, "NP and Computational Intractability". Reduções a partir de 3-SAT com "gadgets" de variável e de cláusula.
- M. R. Garey, D. S. Johnson. *Computers and Intractability: A Guide to the Theory of NP-Completeness*. W. H. Freeman, 1979. Catálogo em que Hitting Set aparece entre os problemas NP-completos de conjuntos e partições (problema SP8), na versão do enunciado.
- R. M. Karp. "Reducibility among Combinatorial Problems". Em *Complexity of Computer Computations*, Plenum Press, 1972, páginas 85 a 103. Mostra 21 problemas NP-completos, entre eles uma variante de Hitting Set em que cada conjunto deve ser intersectado em exatamente um elemento.
- M. Cygan e outros. *Parameterized Algorithms*. Springer, 2015. Capítulo 3, "Bounded Search Trees": a técnica de ramificação usada no nosso resolvedor de Hitting Set.

### Notas de aula e materiais na internet

- Cristina G. Fernandes (Instituto de Matemática e Estatística da Universidade de São Paulo), slides de Análise de Algoritmos sobre redução polinomial e NP-completude (adaptados de Paulo Feofiloff e José Coelho de Pina): <https://www.ime.usp.br/~cris/aulas/16_2_5711/slides/aula22.pdf> e classes P e NP: <https://www.ime.usp.br/~cris/aulas/16_2_5711/slides/aula21.pdf>
- Cristina G. Fernandes, notas "Complexidade computacional" (classes P, NP e o Teorema de Cook): <https://ime.usp.br/~cris/mac5711/complexidade.pdf>
- Flávio K. Miyazawa (Instituto de Computação da Universidade Estadual de Campinas), slides "NP-Completude": <https://ic.unicamp.br/~fkm/lectures/slides-np-completude.pdf>
- Santiago Valdés Ravelo (Instituto de Computação da Universidade Estadual de Campinas), "NP-completude e reduções", Projeto e Análise de Algoritmos II: <https://ic.unicamp.br/~santiago/assets/mc558/MC558___26.pdf>
- David Mount (Universidade de Maryland), "NP-Completeness: 3SAT and Independent Set": <https://www.cs.umd.edu/class/fall2025/cmsc451-0101/Lects/lect16-np-3sat-is.pdf>
- Chan, Har-Peled e Hassanieh (Universidade de Illinois), slides de NP-completude e Cook-Levin: <https://courses.physics.illinois.edu/cs374/fa2020/slides/24_npc.pdf>
- Michael Sipser, Instituto de Tecnologia de Massachusetts, aula em vídeo "Cook-Levin Theorem": <https://ocw.mit.edu/courses/18-404j-theory-of-computation-fall-2020/resources/lecture-16-cook-levin-theorem/>
- Steven Skiena (Universidade Stony Brook), aula com o exercício "Hitting Set é NP-completo": <https://www3.cs.stonybrook.edu/%7Eskiena/373/videos/pdf/L22.pdf>
- Artigo "On the Complexity of Local Search for Weighted Standard Set Problems", arXiv 1004.0871 (usa a mesma construção: um conjunto {x, ¬x} por variável e um conjunto de literais por cláusula): <https://arxiv.org/pdf/1004.0871>
- Formato DIMACS CNF, especificação original: <https://cs.ubc.ca/~babic/doc/dimacs_cnf.pdf>
- PySAT (Ignatiev, Morgado e Marques-Silva), documentação dos resolvedores: <https://pysathq.github.io/docs/html/api/solvers.html>
- OR-Tools CP-SAT (Google): <https://developers.google.com/optimization/cp/cp_solver>
- Transição de fase do 3-SAT aleatório (razão crítica de aproximadamente 4,26): Mézard, Parisi e Zecchina, *Science*, 2002: <https://mae.engr.ucdavis.edu/dsouza/mezardParisiZecScience2002.pdf>
