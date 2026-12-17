# Protocolo do experimento

Versão 1.0 · 2026-11-25 · vinculado à `constitution.md` v1.0 e ao `plano.md` v1.2.

## 1. Objetivo
Investigar o que muda numa suíte de testes unitários escrita pela equipe quando um agente, orientado por uma constituição de projeto e por skills selecionadas pelo pesquisador, (a) amplia a suíte com novos casos e (b) revisa os testes originais.

## 2. Hipóteses (descritivas, sem teste estatístico)
- **H1:** os novos casos N aumentam a cobertura de linhas e de ramificações de O sobre o mesmo escopo e a mesma configuração.
- **H2:** O + N detecta mais defeitos do conjunto congelado do que O.
- **H3:** a revisão justificada de O (que gera R) aumenta a detecção de defeitos mesmo quando a cobertura de linhas quase não muda.
- Resultado nulo em qualquer hipótese é válido e será reportado.

## 3. Escopo, conjuntos e métricas
- Referência: commit `0be9ebe` (tag `baseline-O`). Produção: 72 arquivos `.py` em `src/` e `api/`.
- Conjuntos: O (58 testes unitários), I (33, informativo), N (`test/novos/`), R (O revisado na F3).
- Métricas:
  - cobertura de linhas e de ramificações, cada uma calculada à parte como Σ cobertos / Σ elegíveis, mais o percentual padrão do coverage;
  - diferença em pontos percentuais;
  - detecção de defeitos congelados por suíte;
  - tempos.
  Denominador zero = "não aplicável"; dado ausente = "não medido".
- Comparações: O → O + N; O + N → R + N; O → R (mesmos defeitos, sem N); O → R + N.
- Configuração: `coveragerc-v1`, `COVERAGE_CORE=ctrace`, ambiente `leo-git-stats-exp`, SQLite isolados (`memory.md`, seção 3).

## 4. F2: prioridades, seleção e critério de parada
- **Fonte dos candidatos:** `evidencias/etapa-1/lacunas/comportamentos-candidatos.csv` (F1-T7).
- **Elegibilidade:** prioridade A, `ambiguidade = nao` e fonte `contrato` (**principal**) ou `caracterizacao` (**complemento**). Candidatos `decisao` e ambíguos ficam fora (decisão do pesquisador). Lista gerada por `evidencias/scripts/selecionar_elegiveis.py` em `evidencias/etapa-2/selecao/candidatos-elegiveis.csv`.
- **Lotes, em ordem:**

| Lote | Módulos | Principal | Complemento |
|---|---|---|---|
| L1 | `presentation/visual_algorithms`, `presentation/stats_formatter` | 12 | 10 |
| L2 | `utils/privacy`, `utils/helpers`, `utils/decorators` | 20 | 12 |
| L3 | `core/repository_filter`, `core/display_settings` | 10 | 3 |
| L4 | `themes/loader`, `presentation/svg_template` | 4 | 2 |
| L5 | `generators/commit_calendar`, `generators/stats_history` | 16 | 17 |
| L6 | `api/models/requests`, `api/services/notification_dispatcher`, `api/deps/token_scope` | 14 | 1 |

- **Seleção dentro do lote:** até **12 casos**.
  - Primeiro os principais. A preferência vai para os que exercitam linhas ou ramos que a F1 deixou descobertos (`rodada-01/coverage.json`) e para tipos variados (limite, exceção, alternativo).
  - Os casos de complemento entram só se houver menos de 6 principais válidos.
  - Antes de escrever, o executor confere a fonte citada. Se ela não sustentar a expectativa, o candidato é reclassificado como ambíguo e descartado, com o motivo registrado.
  - A seleção fica registrada em `evidencias/etapa-2/<lote>/selecao.md` **antes** da escrita dos testes.
- **Suspeita de defeito:** quando o contrato e o código divergirem, o caso vira achado (constituição, P5). Não entra em N e a produção não é alterada.
- **Critério de parada:** o primeiro que ocorrer entre (a) concluir os 6 lotes ou (b) uma decisão do pesquisador de encerrar.
- **Validação por lote:**
  - N sozinho e cada arquivo de N isolado;
  - O + N com cobertura (rodada `lote-Lx`);
  - diffs P1 e P2 vazios;
  - busca dos padrões proibidos (P3, P7 e P8);
  - `git status` sem efeitos colaterais.
  Depois disso, o coordenador revisa o lote e faz o commit local.

## 5. F2-T5 e F3: defeitos congelados
- Ao fim da F2, um conjunto fixo de mutações é gerado mecanicamente: operadores fixos e semente registrada, aplicados aos módulos exercitados por O ou N. O conjunto é congelado com a tag `defeitos-congelados` **antes** de qualquer revisão de O.
- Classes de resultado: detectado, sobrevivente, equivalente confirmado, inconclusivo, inválido, timeout. O índice usa como denominador os mutantes válidos e não equivalentes.
- Defeitos dirigidos (F3) formam uma categoria separada e ficam fora do índice principal.

## 6. Ameaças à validade (registro inicial)
- A seleção de módulos é feita pelo coordenador a partir de uma análise estática gerada por agente.
- As expectativas de "contrato" dependem de documentação que pode estar desatualizada.
- Os testes de N são escritos e avaliados no mesmo ciclo (os defeitos congelados mitigam isso).
- O estudo usa um único projeto, com histórico curto (09/02 a 20/02/2026).
