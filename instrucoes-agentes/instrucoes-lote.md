# Instruções para o executor de um lote da F2 (v1.0)

Use estas instruções em todos os lotes `Lx` (L1…L6). Escreva em português.

## 0. Leitura obrigatória (antes de qualquer ação)
1. `constitution.md` (raiz): os princípios P1–P12 valem acima de qualquer skill.
2. `docs/experimento-ia/memory.md` (inteiro).
3. `docs/experimento-ia/protocolo.md`, seção 4.
4. Skills indicadas no pedido, em `%USERPROFILE%\.codex\skills\<nome>\SKILL.md`. Use só o que ajudar nesta tarefa; registre os trechos usados, a ação concreta e o que foi ignorado.

Ambiente: `conda run --no-capture-output -n leo-git-stats-exp python ...` ou `%USERPROFILE%\.conda\envs\leo-git-stats-exp\python.exe` diretamente. No Git Bash, `python` é o atalho da Microsoft Store e não funciona. Rode sempre a partir da raiz do repositório.

## 1. Seleção (antes de escrever qualquer teste)
- Filtre `docs/experimento-ia/evidencias/etapa-2/selecao/candidatos-elegiveis.csv` pela coluna `lote = Lx`.
- Escolha **até 12** casos, seguindo a seção 4 do protocolo:
  - principais primeiro;
  - preferência pelos que exercitam linhas ou ramos descobertos em `docs/experimento-ia/evidencias/etapa-1/rodada-01/coverage.json` (`missing_lines` e `missing_branches`);
  - variedade de tipos;
  - complemento só se houver menos de 6 principais válidos.
- Para cada candidato escolhido, **abra a fonte citada** (docstring, README ou CHANGELOG, caminho:linha) e confirme que ela sustenta a expectativa exata. Se não sustentar, descarte e registre o motivo.
- Se o código divergir do contrato, o caso **não** entra em N (P5). Crie `docs/experimento-ia/evidencias/etapa-2/achados/<Lx>-<Cid>/` com:
  - `reproducao.py` (script avulso, sem `test_` no nome);
  - `saida.txt` (rode com `python -I`);
  - `achado.md` (contrato citado, comportamento observado, por que é suspeita).
- Grave `docs/experimento-ia/evidencias/etapa-2/<Lx>/selecao.md` com:
  - a tabela de selecionados (Cid, função, comportamento, tipo, fonte, caminho:linha, expectativa exata, linhas ou ramos descobertos que pretende exercitar);
  - os descartados e os achados, com motivo.

## 2. Escrita de N
- Arquivos permitidos: `test/novos/__init__.py`, `test/novos/conftest.py` e `test/novos/test_<modulo>_n.py`. Se `conftest.py` ou `__init__.py` ainda não existirem, crie-os. O `conftest.py` registra os marcadores `contrato`, `decisao` e `caracterizacao` via `pytest_configure` (`config.addinivalue_line("markers", ...)`). Não altere o que lotes anteriores já escreveram, exceto para acrescentar.
- Cada teste:
  - tem um marcador de fonte (`@pytest.mark.contrato` etc.);
  - traz uma docstring curta com `Cid` e fonte (caminho:linha);
  - faz uma asserção de valor exato (P3);
  - quando houver exceção, a afirma pelo tipo específico (P7);
  - é isolado (P6: sem rede, sem relógio real, só `tmp_path`, sem escrita na árvore);
  - é unitário (P8).
- Nome do teste: `test_<Cid>_<comportamento_curto>`.
- **Regra de classificação (P4, decisão do coordenador após o L2):** use `contrato` só quando a fonte citada sustenta o **valor exato** afirmado. Se a fonte sustenta apenas a intenção e os valores exatos vêm do código, marque `caracterizacao` (ou estreite a asserção ao que a fonte sustenta).

## 3. Validação (registre comando, horários e código de saída)
Diretório temporário de SQLite novo por execução, fora do repositório (variáveis `DATABASE_PATH`, `SNAPSHOTS_DB_PATH` e `WEBHOOKS_DB_PATH`).
1. `git status --porcelain` antes.
2. Cada arquivo novo ou alterado deste lote, sozinho: `python -m pytest -p no:cacheprovider -q <arquivo>`.
3. N inteiro: `python -m pytest -p no:cacheprovider -q test/novos`.
4. Se um teste falhar na referência:
   - teste errado: corrija o teste;
   - produção diverge do contrato: remova o teste de N e transforme o caso em achado (P5).
   Nunca altere a produção.
5. **Rodada `lote-Lx` de O + N com cobertura**, em `docs/experimento-ia/evidencias/etapa-2/<Lx>/rodada-lote-<Lx>/`:
   - `COVERAGE_CORE=ctrace` e `COVERAGE_FILE=<dir>/.coverage`;
   - `python -m coverage erase --rcfile=docs/experimento-ia/evidencias/config/coveragerc-v1`;
   - `python -m coverage run --rcfile=... -m pytest -p no:cacheprovider -rA --junitxml=<dir>/junit.xml test/core test/test_core_config.py test/test_core_environment.py test/test_presentation.py test/novos`;
   - `coverage json -o <dir>/coverage.json` e `coverage report > <dir>/coverage-report.txt` (sem HTML);
   - `python -I docs/experimento-ia/evidencias/scripts/agregar_cobertura.py <dir>/coverage.json docs/experimento-ia/evidencias/config/escopo-producao-arquivos.txt <dir> > <dir>/agregado.txt` (o 3º argumento é o DIRETÓRIO de saída);
   - guarde stdout, stderr, `exit-code.txt`, `comandos.log` e `coveragerc-usado`.
6. Verificações da constituição (salve em `<Lx>/verificacoes.txt`):
   - P1: `git diff baseline-O -- src api generate.py generate_test.py config.yml pyproject.toml requirements.txt requirements-dev.txt`, que deve sair vazio;
   - P2: `git diff baseline-O -- test/core test/api test/test_core_config.py test/test_core_environment.py test/test_presentation.py test/__init__.py`, que deve sair vazio;
   - coleta de O = 58 (`--collect-only -q` com o seletor de O);
   - P3, P7 e P8: `grep -nE ">= 0|raises\(Exception|ASGITransport|AsyncClient|TestClient|datetime\.now|date\.today" test/novos/`. Explique cada ocorrência ou corrija;
   - `git status --porcelain` depois: nada fora de `test/novos/` e `docs/experimento-ia/`.

## 4. Rastreabilidade e relatório
- `docs/experimento-ia/evidencias/etapa-2/<Lx>/rastreabilidade-lote.csv` com as colunas:
  `teste_id,cid,modulo,funcao,comportamento,tipo,fonte_expectativa,referencia_fonte,principio_aplicado,skill_aplicada,arquivo_teste,resultado,evidencia`
- `docs/experimento-ia/evidencias/etapa-2/<Lx>/relatorio-agente-<Lx>.md` com as seções:
  comandos executados; seleção; testes escritos; validação; achados; desvios e falhas; princípios aplicados (P-ID e decisão concreta); skills lidas (trechos, ação, ignorado); sugestões para memory.md.
- **Não faça commit nem push.**

## 5. Resposta final ao coordenador (até 20 linhas)
- Nº de testes escritos por fonte (contrato e caracterização) e por tipo.
- Resultado de N e de O + N (aprovados, falhos e erros).
- Linhas e ramos de O + N (cob/eleg e %), mais a diferença em pontos percentuais contra a F1 (28,26% e 25,52%).
- Achados criados, descartes, verificações P1/P2 e greps, efeitos colaterais.
- Caminhos.
