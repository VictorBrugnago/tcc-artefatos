# Artefatos experimentais do TCC: agentes de IA generativa na melhoria de testes unitários

Este repositório reúne os artefatos do Trabalho de Conclusão de Curso (TCC) abaixo. O objetivo é permitir a conferência e a reaplicação do experimento.

- **Título:** Avaliação Experimental de Agentes de Inteligência Artificial Generativa na Melhoria da Qualidade de Testes Unitários
- **Tipo:** Trabalho de Conclusão de Curso, Bacharelado em Engenharia da Computação
- **Instituição:** Instituto Federal de Educação, Ciência e Tecnologia de Mato Grosso (IFMT), Campus Cuiabá Cel. Octayde Jorge da Silva, Departamento de Computação
- **Autor:** João Victor Brugnago de Rezende
- **Orientador:** Prof. Dr. Ed Wilson Tavares Ferreira
- **Ano:** 2026

## O que é o experimento

Agentes do Claude Code ampliaram e revisaram a suíte de testes unitários do projeto de código aberto git-statistics. O trabalho foi dividido em três fases:

- **F1, linha de base:** seleção e medição da suíte unitária original (O).
- **F2, ampliação:** escrita dos testes novos (N), em lotes pequenos e rastreáveis.
- **F3, revisão:** revisão justificada dos testes originais, que formou a suíte R.

As suítes foram comparadas por cobertura de linhas e de ramificações e pela detecção de defeitos introduzidos por mutação.

O código do git-statistics **não** está neste repositório. O experimento usou o commit `0be9ebe69afebd583360d6ea30a2e5ed9a42c5db` (versão 2.7.4) de https://github.com/leonardokr/leo-git-statistics.

## Conteúdo

| Pasta | Arquivo | Para que serve | Fase |
|---|---|---|---|
| `instrucoes-agentes/` | `constitution.md` | Os 12 princípios (P1 a P12) que os agentes seguiram | F1 a F3 |
| | `CLAUDE.md` | Arquivo que o Claude Code carrega no início de cada sessão; importa a constituição e a memória | F1 a F3 |
| | `memory.md` | Memória compartilhada entre os agentes (versão final) | F1 a F3 |
| | `protocolo.md` | Protocolo das fases, dos lotes e das medições | F1 a F3 |
| | `instrucoes-lote.md` | Instruções comuns aos lotes de escrita dos testes novos | F2 |
| | `agent-skills.md` | As cinco *Agent Skills* usadas: origem e resumo SHA-256 | F1 a F3 |
| `configuracao/` | `coveragerc-v1` | Configuração da medição de cobertura | F1 a F3 |
| | `escopo-producao-arquivos.txt` | Os 72 arquivos de produção medidos | F1 a F3 |
| | `selecao-O.txt` | Seletor dos 58 testes da suíte original (O) | F1 |
| | `pip-freeze.txt` | Versões dos pacotes Python | F1 |
| | `especificacao-mutacao.md` | Operadores, semente e regras do conjunto de defeitos | F2 e F3 |
| `scripts/` | `mutacao.py` | Gera, executa e resume os mutantes | F2 e F3 |
| | `agregar_cobertura.py`, `registrar_metricas.py` | Cálculo e registro da cobertura | F1 a F3 |
| | `selecionar_elegiveis.py`, `consolidar_rastreabilidade.py` | Seleção dos comportamentos e rastreabilidade dos testes | F2 |
| | `pareado_mutacao.py`, `deteccao_por_fonte.py`, `consolidar_deteccao.py`, `ganho_alvo_vs_incidental.py`, `atualizar_manifesto_R.py` | Comparações entre as suítes | F2 e F3 |
| | `run_round.sh` | Rodada de medição | F1 |
| | `run_round_final_F2.sh`, `run_round_final_F3.sh` | Rodadas finais de medição | F2 e F3 |
| `resultados/` | `testes-N/` | Os testes novos (N), gravados em `test/novos/` no experimento | F2 |
| | `diff-O-para-R.patch` | As revisões dos testes originais (O para R) | F3 |
| | `rastreabilidade.csv` | Fonte da expectativa de cada teste de N | F2 |
| | `manifesto-testes.csv` | Testes de O e o mapeamento de O para R | F1 e F3 |
| | `metricas.csv` | Medições de cobertura | F1 a F3 |
| | `deteccao-defeitos.csv` | Resultado de cada mutante nas suítes O, O + N, R e R + N | F2 e F3 |
| `folheto/` | `folheto-repositorio.pdf`, `folheto-repositorio.png` | Folheto de apresentação do repositório (Apêndice B do TCC) | |

## Como reaplicar

1. Clone o git-statistics e faça o checkout do commit `0be9ebe` (versão 2.7.4).
2. Crie um ambiente com Python 3.13 e instale as versões de `configuracao/pip-freeze.txt`. No experimento: pytest 9.2.0, pytest-asyncio 1.5.0, coverage 7.17.5 e pytest-cov 7.1.0.
3. Copie para a raiz do clone os arquivos de `instrucoes-agentes/`. O `CLAUDE.md` espera `constitution.md` na raiz e `memory.md`, `protocolo.md` e `metricas.csv` em `docs/experimento-ia/`. Os scripts esperam `coveragerc-v1` e `escopo-producao-arquivos.txt` em `docs/experimento-ia/evidencias/config/`.
4. Obtenha as cinco *Agent Skills* nos repositórios indicados em `instrucoes-agentes/agent-skills.md` e confira o resumo SHA-256 de cada uma.
5. Execute sempre a partir da raiz do clone. Aponte `DATABASE_PATH`, `SNAPSHOTS_DB_PATH` e `WEBHOOKS_DB_PATH` para um diretório temporário fora do repositório e use `COVERAGE_CORE=ctrace`. Os scripts `run_round*.sh` mostram a sequência completa.
6. Para conferir os resultados sem os agentes, copie `resultados/testes-N/` para `test/novos/` e aplique `resultados/diff-O-para-R.patch` para obter R.

## Observações

- Os caminhos absolutos da máquina do autor foram trocados por `%USERPROFILE%` (nos arquivos `.md`) e `$HOME` (nos scripts). Fora isso, os arquivos são os usados no experimento. Os caminhos citados dentro deles (por exemplo, `docs/experimento-ia/evidencias/...`) são os do experimento.
- Os arquivos das *Agent Skills* não estão aqui; veja `instrucoes-agentes/agent-skills.md`.

## Licença

Veja `LICENCA.md`.

## Como citar

REZENDE, João Victor Brugnago de. **Avaliação experimental de agentes de inteligência artificial generativa na melhoria da qualidade de testes unitários**. 2026. Trabalho de Conclusão de Curso (Bacharelado em Engenharia da Computação) – Instituto Federal de Educação, Ciência e Tecnologia de Mato Grosso, Campus Cuiabá Cel. Octayde Jorge da Silva, Cuiabá, 2026. Orientador: Prof. Dr. Ed Wilson Tavares Ferreira.
