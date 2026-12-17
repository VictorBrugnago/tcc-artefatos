#!/bin/bash
# uso: run_round.sh <nome-rodada> <O|I> <html:0|1>   (executar a partir da raiz do repositorio)
set -u
NOME=$1; SUITE=$2; HTML=$3
REPO=$(pwd)
DIR=docs/experimento-ia/evidencias/etapa-1/$NOME
RC=docs/experimento-ia/evidencias/config/coveragerc-v1
TMPD="$HOME/AppData/Local/Temp/leo-exp-db/etapa1-$NOME"
mkdir -p "$DIR" "$TMPD"
if [ "$SUITE" = O ]; then SEL="test/core test/test_core_config.py test/test_core_environment.py test/test_presentation.py"; else SEL="test/api"; fi
export COVERAGE_CORE=ctrace COVERAGE_FILE="$DIR/.coverage"
export DATABASE_PATH="$TMPD/stats.db" SNAPSHOTS_DB_PATH="$TMPD/snapshots.db" WEBHOOKS_DB_PATH="$TMPD/webhooks.db"
PY="conda run --no-capture-output -n leo-git-stats-exp python"
{
echo "diretorio: $REPO"; echo "rodada: $NOME suite: $SUITE html: $HTML"
echo "env: COVERAGE_CORE=$COVERAGE_CORE COVERAGE_FILE=$COVERAGE_FILE DATABASE_PATH=$DATABASE_PATH SNAPSHOTS_DB_PATH=$SNAPSHOTS_DB_PATH WEBHOOKS_DB_PATH=$WEBHOOKS_DB_PATH"
echo "--- git status antes"; date '+%Y-%m-%d %H:%M:%S %z'
} > "$DIR/comandos.log"
git status --porcelain > "$DIR/git-status-antes.txt"
echo "\$ $PY -m coverage erase --rcfile=$RC" >> "$DIR/comandos.log"
$PY -m coverage erase --rcfile=$RC >> "$DIR/comandos.log" 2>&1; echo "saida=$?" >> "$DIR/comandos.log"
CMD="$PY -m coverage run --rcfile=$RC -m pytest -p no:cacheprovider -rA --junitxml=$DIR/junit.xml $SEL"
echo "\$ $CMD" >> "$DIR/comandos.log"
INI=$(date '+%Y-%m-%d %H:%M:%S %z'); S=$(date +%s)
$CMD > "$DIR/pytest-stdout.log" 2> "$DIR/pytest-stderr.log"; RC_RUN=$?
FIM=$(date '+%Y-%m-%d %H:%M:%S %z'); E=$(date +%s)
{ echo "inicio: $INI"; echo "fim: $FIM"; echo "duracao_s: $((E-S))"; echo "codigo_saida_pytest: $RC_RUN"; } >> "$DIR/comandos.log"
echo $RC_RUN > "$DIR/exit-code.txt"
run() { echo "\$ $*" >> "$DIR/comandos.log"; "$@" >> "$DIR/comandos.log" 2>&1; echo "saida=$?" >> "$DIR/comandos.log"; }
$PY -m coverage json --rcfile=$RC -o "$DIR/coverage.json" >> "$DIR/comandos.log" 2>&1; echo "\$ coverage json -> saida=$?" >> "$DIR/comandos.log"
$PY -m coverage report --rcfile=$RC > "$DIR/coverage-report.txt" 2>&1; echo "\$ coverage report -> saida=$?" >> "$DIR/comandos.log"
if [ "$HTML" = 1 ]; then
  $PY -m coverage html --rcfile=$RC -d docs/experimento-ia/evidencias/etapa-1/html >> "$DIR/comandos.log" 2>&1; echo "\$ coverage html -> saida=$?" >> "$DIR/comandos.log"
fi
cp $RC "$DIR/coveragerc-usado"
$PY -m coverage debug config --rcfile=$RC > "$DIR/coverage-debug-config.txt" 2>&1
$PY -I docs/experimento-ia/evidencias/scripts/agregar_cobertura.py "$DIR/coverage.json" docs/experimento-ia/evidencias/config/escopo-producao-arquivos.txt > "$DIR/agregado.txt" 2>&1; echo "\$ agregador -> saida=$?" >> "$DIR/comandos.log"
git status --porcelain > "$DIR/git-status-depois.txt"
echo "fim script: $(date '+%Y-%m-%d %H:%M:%S %z')" >> "$DIR/comandos.log"
