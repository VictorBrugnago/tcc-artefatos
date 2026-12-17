# memory.md: contexto compartilhado dos agentes

> Leia este arquivo antes de qualquer ação. Só o coordenador escreve aqui. Para sugerir acréscimos, use a seção "Sugestões para memory.md" do seu `relatorio-agente.md`.
> Versão: 1.1 · atualizado em 2026-11-25 08:55 -0400 · fase atual: **F3 concluída (checkpoint F3)**

## 1. Glossário
- **O**: suíte unitária original, isto é, os testes da referência selecionados pela regra da F1-T3. O seletor exato fica em `evidencias/etapa-1/selecao-O.txt`.
- **I**: testes de `test/api/` (integração em processo via httpx ASGI). São medidos à parte e ficam **fora** das comparações principais.
- **N**: testes novos da F2, gravados em `test/novos/`. São congelados no fim da F2 (tag `N-congelado`).
- **R**: a suíte O depois das revisões justificadas da F3. Mapa entre versões em `manifesto-testes.csv`.
- **Defeitos congelados**: mutações geradas mecanicamente antes da F3 (tag `defeitos-congelados`). **Defeitos dirigidos**: criados para uma suspeita específica; ficam fora do índice principal.
- **Fonte da expectativa** (vale para N e R): `contrato` (docstring, README ou CHANGELOG), `decisão` (do pesquisador) ou `caracterização` (só o comportamento atual).

## 2. Regras fixas
1. **Nunca rodar `git push`.** O pushurl local está travado (`no-push`). Commits só na branch local `experimento-ia`.
2. Não alterar o código de produção (`src/`, `api/`, scripts da raiz) nem a configuração original (`pyproject.toml`, `requirements*.txt`).
3. Não alterar arquivos de O (`test/core/**`, `test/test_*.py`, `test/__init__.py`, `test/api/**`) antes da F3.
4. Cada agente grava somente em `docs/experimento-ia/evidencias/<rodada>/` (e em `test/novos/` na F2). Os arquivos consolidados (`diario.md`, `metricas.csv`, `manifesto-testes.csv`, `rastreabilidade.csv`, `estado-atual.md`, este arquivo) são do coordenador.
5. Toda execução registra o comando completo, o diretório, o código de saída, o início e o fim com fuso (`date '+%Y-%m-%d %H:%M:%S %z'`) e o log completo.
6. Tentativas que falharam são preservadas. Nunca sobrescrever uma evidência: crie uma nova rodada (`etapa-1/rodada-02`).
7. Exemplos e metas que aparecem nas skills (cobertura acima de 80% etc.) **não** são critérios nem medições deste estudo.
8. Não incluir tokens, e-mails ou dados pessoais nas evidências.

## 3. Ambiente
- Conda: `C:\ProgramData\miniconda3\Scripts\conda.exe` (26.9.4).
- Ambiente do experimento: **`leo-git-stats-exp`**, clonado de `python-313-base` (Python 3.13.18). Nunca instalar nada em `python-313-base`. Sem upgrades depois do freeze da F1.
- Executar sempre a partir da raiz do repositório: `conda run --no-capture-output -n leo-git-stats-exp python -m pytest ...`
- Isolamento dos SQLite (obrigatório em toda rodada): `DATABASE_PATH`, `SNAPSHOTS_DB_PATH` e `WEBHOOKS_DB_PATH` apontando para um diretório temporário fora do repositório.
- Cobertura: rcfile `docs/experimento-ia/evidencias/config/coveragerc-v1` (definido na F1-T4); `COVERAGE_CORE` fixado na F1-T4; `coverage erase` antes de cada medição.

## 4. Referência e marcos
- Repositório: origin `github.com/leonardokr/leo-git-statistics`. Histórico de 338 commits, de 09/02 a 20/02/2026.
- Referência: commit `0be9ebe69afebd583360d6ea30a2e5ed9a42c5db` (v2.7.4), tag local `baseline-O`.
- Cópia externa: `..\leo-git-statistics-baseline-20261125\` (bundle, zip e manifesto SHA-256 conferido).
- Tags previstas: `baseline-O`, `N-congelado`, `defeitos-congelados`, `R`.

## 5. Decisões vigentes
- D2 (confirmada na F1-T3): O = 58 testes unitários (`test/core test/test_core_config.py test/test_core_environment.py test/test_presentation.py`). I = 33 testes de `test/api`. Regra: unitário = classe ou função isolada, sem pilha HTTP; leitura somente leitura de ativos versionados (`config.yml`, `src/themes`) é permitida. Seletores em `evidencias/etapa-1/selecao-O.txt`.
- Versões fixadas (F1-T2): Python 3.13.18, pytest 9.2.0, pytest-asyncio 1.5.0, coverage 7.17.5 (CTracer), pytest-cov 7.1.0. Ver `pip-freeze.txt`.
- Medição (F1-T4): `COVERAGE_CORE=ctrace`; `COVERAGE_FILE` dentro do diretório da rodada; rcfile `evidencias/config/coveragerc-v1` (branch=True, source=src,api). Escopo: 72 arquivos .py (`evidencias/config/escopo-producao-arquivos.txt`).
- D4: escopo de produção = `src/` + `api/` inteiros, sem omissões. `mock_stats.py` e `generate_static_api.py` ficam marcados. Scripts da raiz ficam fora.
- D5: mutação por script próprio com operadores fixos e semente, via `git worktree`. F2 com no máximo 6 lotes, ou até cobrir as funções públicas dos módulos de prioridade A.
- Cobertura de linhas e de ramificações calculada **separadamente** a partir do JSON.
- Skills selecionadas pelo pesquisador para a F1: python-pro, test-automator, evidence-collector, reality-checker, debugger (só se houver falha). Arquivos em `%USERPROFILE%\.codex\skills\<nome>\SKILL.md`.

## 5b. Linha de base (F1, válida)
- O: 58/58 aprovados. Linhas 1000/3539 = 28,26%. Ramos 173/678 = 25,52%. Padrão coverage (combinado) 27,82%. `src/` sozinho: 1000/2379 linhas e 173/478 ramos; `api/`: 0%.
- I: 33/33 aprovados; linhas 1246/3539, ramos 82/678.
- Ferramentas de medição: `evidencias/etapa-1/validacao/run_round.sh`, `evidencias/scripts/agregar_cobertura.py` (`python -I agregar_cobertura.py <json> <escopo> [saida]`), `evidencias/scripts/registrar_metricas.py` (acrescenta linhas a `metricas.csv`).
- Lacunas: `evidencias/etapa-1/lacunas/comportamentos-candidatos.csv` (585 candidatos, IDs C001…). Os candidatos `decisao` e `ambiguidade=sim` só entram com decisão do pesquisador.
- Suspeitas de defeito de produto (22) em `lacunas-por-modulo.md`: NÃO corrigir a produção; registrar evidência à parte.

## 6. Armadilhas conhecidas
- `conda run ... python -c "<várias linhas>"` falha (o conda não aceita quebra de linha no argumento). Use um arquivo de script ou `%USERPROFILE%\.conda\envs\leo-git-stats-exp\python.exe` diretamente.
- `PytestDeprecationWarning` do pytest-asyncio (`asyncio_default_fixture_loop_scope`) é esperado na referência; não é regressão.
- O "% padrão" do coverage mistura linhas e ramos: reportar sempre linhas, ramos e o padrão.
- Importar `src.db.snapshots` ou `src.db.webhooks` cria SQLite no momento do import, daí o isolamento por variável de ambiente.
- `Environment` lê `config.yml` relativo ao diretório de execução, por isso rodar sempre a partir da raiz.
- `generate_test.py` (na raiz) bate com o padrão `*_test.py`; não passar `.` como caminho ao pytest.
- `test/load/locustfile.py` é teste de carga contra servidor real e não é coletado.
- `test/api/*` injeta `sys.modules['gen']` (commit 3b94a6b, "pybreaker compatibility").

## 7. F2: como trabalhar nos lotes
- Leia `constitution.md` (raiz) antes de agir. O `CLAUDE.md` importa `@constitution.md` e `@docs/experimento-ia/memory.md`.
- Protocolo: `docs/experimento-ia/protocolo.md`, seção 4. Candidatos elegíveis: `evidencias/etapa-2/selecao/candidatos-elegiveis.csv` (colunas `lote` e `elegibilidade`).
- N fica em `test/novos/` (com `__init__.py` e `conftest.py` próprios). Um arquivo por módulo: `test/novos/test_<modulo>_n.py`. Marcadores `contrato`, `decisao` e `caracterizacao` registrados no `conftest.py` de `test/novos/` (via `pytest_configure`; o `pyproject.toml` não pode ser alterado).
- Seletor de N: `test/novos`. Seletor de O + N: seletor de O + `test/novos`.
- Saídas do lote em `evidencias/etapa-2/<Lx>/`: `selecao.md` (antes da escrita), `rodada-lote-<Lx>/` (O + N com cobertura), `rastreabilidade-lote.csv`, `relatorio-agente-<Lx>.md`. Achados em `evidencias/etapa-2/achados/<Lx>-<id>/`.
- Executores não fazem commit; o coordenador revisa e faz o commit de cada lote.

## 8. Resultados da F2 e regras para a F3
- O + N oficial: `evidencias/etapa-2/final/OmaisN-01/` (1464/3539 linhas; 263/678 ramos). N congelado (tag `N-congelado`): **não alterar `test/novos/` na F3**.
- Mutação: conjunto congelado (tag `defeitos-congelados`, 400 mutantes). Executar com `mutacao.py executar --suite <nome> --seletor "<args>" --saida <csv>`. O runner cria a worktree a partir da tag `N-congelado`. **Na F3 a worktree precisa conter R**: confirme no relatório T5a como o runner escolhe o commit e, se for preciso usar outro commit, registre como desvio e peça decisão ao coordenador antes.
- Armadilha: alguns IDs de teste de N contêm `;`. Não separe `testes_falhos` por `;` para atribuir; use regex por `::test_C\d+`.
- Scripts do coordenador: `pareado_mutacao.py`, `deteccao_por_fonte.py`, `consolidar_deteccao.py` e `ganho_alvo_vs_incidental.py` em `evidencias/scripts/`.
