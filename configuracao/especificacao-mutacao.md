# Especificação do conjunto de defeitos congelados (F2-T5), v1.0

Redigida pelo coordenador **antes** da F3 e antes de qualquer revisão de O. Uma mudança desta especificação gera a v1.1 e um desvio registrado no diário.

## 1. Ferramenta
Script próprio `docs/experimento-ia/evidencias/scripts/mutacao.py` (Python 3.13, só biblioteca padrão: `ast`, `random`, `subprocess`, `json`). Motivo: o mutmut 3 não roda nativamente no Windows, e um script próprio torna cada mutante um diff auditável. Versão do script = hash SHA-256 do arquivo, registrado.

## 2. Alvo
- Módulos de produção com **pelo menos uma linha executada por O ou por O + N** na rodada final da F2-T4 (`covered_lines > 0`). Os demais ficam fora (nenhuma suíte os exercita; a comparação seria trivial).
- Pontos de mutação: só em **linhas executadas por O ∪ (O + N)**. Mutantes em linhas que nenhuma suíte executa seriam sobreviventes triviais para todas.
- Ficam fora: docstrings, anotações de tipo, `__repr__` e logging (`logger.*`, `logging.*`), `src/core/mock_stats.py` e `src/core/graphql_queries.py` (texto de consultas).

## 3. Operadores (fixos)
| Código | Mutação |
|---|---|
| ROR | `<`↔`<=`, `>`↔`>=`, `==`↔`!=`, `is`↔`is not`, `in`↔`not in` |
| AOR | `+`↔`-`, `*`↔`/`, `//`→`/`, `%`→`*` (somente operandos numéricos não literais de string) |
| LCR | `and`↔`or` |
| UOI | remove `not` |
| CRP | inteiro `n` → `n + 1` (0 → 1, 1 → 2); `True`↔`False` |
| RET | `return <expr>` → `return None` (só quando `<expr>` não é `None`) |
| EXC | `raise ...` → `pass` |
| COND | condição de `if` / `elif` / `while` → negada (`not (<cond>)`) |

Aplicação por substituição textual nas posições (linha/coluna) dadas pelo AST, preservando o resto do arquivo. Cada mutante = 1 mudança. Todo mutante passa por `compile()` antes de rodar; se falhar, é classificado **inválido**.

## 4. Amostragem
- Gerar todos os mutantes possíveis (população), depois sortear **até 400** com `random.Random(20261125)`, estratificado proporcionalmente por módulo (mínimo 1 por módulo-alvo).
- O manifesto (`mutantes.csv`: id, módulo, linha, coluna, operador, original, mutado, sha do diff) e os diffs (`diffs/<id>.patch`) são gerados e **congelados** (tag `defeitos-congelados`) antes de qualquer execução contra as suítes.

## 5. Execução
- Para cada mutante: worktree temporária a partir do commit congelado (`git worktree add`, fora do repositório) ou cópia de `src/` e `api/` num diretório temporário, mais aplicação do patch. A árvore principal nunca é alterada.
- Suítes da F2: **O** (seletor de O) e **O + N** (seletor de O + `test/novos`). Na F3, também **R** e **R + N** com o mesmo conjunto.
- Comando: `python -m pytest -p no:cacheprovider -q --tb=line -rfE <seletor>`, com SQLite isolado e timeout por execução de 60 s (cerca de 10× o tempo da referência).
- Antes de tudo, cada suíte roda sem mutante na mesma infraestrutura e precisa passar 100%. Isso garante que nenhuma falha é preexistente.

## 6. Classificação por mutante e por suíte
| Classe | Regra |
|---|---|
| detectado | ≥ 1 teste falha (assert ou exceção dentro do teste), com coleta normal |
| morto_na_coleta | erro de importação ou de coleta (o mutante quebra o import do módulo); reportado à parte, **fora do índice** |
| sobrevivente | todos os testes passam |
| timeout | excedeu 60 s |
| invalido | não compila |
| equivalente_confirmado | sobrevivente que o coordenador demonstra ser semanticamente equivalente (justificativa por escrito); excluído do índice |
| inconclusivo | resultado não reprodutível em 2 execuções |

Registrar por mutante e por suíte os IDs dos testes que falharam (permite atribuir a detecção a testes de O ou de N).

## 7. Índice
Índice de detecção = detectados / (detectados + sobreviventes + timeouts). Denominador: mutantes válidos, não equivalentes, não mortos na coleta e não inconclusivos. Reportado por suíte, por módulo e por operador, mais o total. Os dois números absolutos sempre aparecem.

## 8. Saídas
`docs/experimento-ia/evidencias/etapa-2/mutacao/`: `mutantes.csv`, `diffs/`, `populacao.txt` (contagem total antes da amostra), `resultados-O.csv`, `resultados-O+N.csv`, `resumo.md`, `comandos.log`. Na F3: `evidencias/etapa-3/mutacao/resultados-R.csv` e `resultados-R+N.csv`. Consolidação em `docs/experimento-ia/deteccao-defeitos.csv`.

## Adendo v1.1 (2026-11-25 10:08, antes da F3; não altera o conjunto congelado)
- Na F3, `mutacao.py executar` roda com `--ref R` (o commit com R e N congelado) para as suítes R e R + N. O script já aceita `--ref` (padrão `N-congelado`); nada no script, em `mutantes.csv` ou em `diffs/` muda. Os patches tocam só `src/` e `api/`, que são idênticos em `N-congelado` e `R` (P1). Antes de executar, verificar com `validar --ref R`.
- Defeitos dirigidos da F3 ficam em `evidencias/etapa-3/dirigidos/`, com IDs D01…, fora do índice principal.
