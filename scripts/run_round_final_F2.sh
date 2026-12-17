#!/bin/bash
# Adaptado de etapa-1/validacao/run_round.sh.
# uso: run_round_final.sh <nome> <html:0|1> <cov:0|1> <extra-pytest-args> <seletor...>   (a partir da raiz)
set -u
NOME=$1; HTML=$2; COV=$3; EXTRA=$4; shift 4; SEL="$*"
REPO=$(pwd)
DIR=docs/experimento-ia/evidencias/etapa-2/final/$NOME
RC=docs/experimento-ia/evidencias/config/coveragerc-v1
TMPD=$(mktemp -d "$HOME/AppData/Local/Temp/leo-exp-db-final-$NOME-XXXXXX")
mkdir -p "$DIR"
export COVERAGE_CORE=ctrace COVERAGE_FILE="$REPO/$DIR/.coverage"
export DATABASE_PATH="$TMPD/stats.db" SNAPSHOTS_DB_PATH="$TMPD/snapshots.db" WEBHOOKS_DB_PATH="$TMPD/webhooks.db"
PY="$HOME/.conda/envs/leo-git-stats-exp/python.exe"
{
echo "diretorio: $REPO"; echo "rodada: $NOME cov=$COV html=$HTML extra='$EXTRA'"
echo "env: COVERAGE_CORE=$COVERAGE_CORE COVERAGE_FILE=$COVERAGE_FILE DATABASE_PATH=$DATABASE_PATH SNAPSHOTS_DB_PATH=$SNAPSHOTS_DB_PATH WEBHOOKS_DB_PATH=$WEBHOOKS_DB_PATH"
echo "HEAD: $(git rev-parse HEAD)"; date '+%Y-%m-%d %H:%M:%S %z'
} > "$DIR/comandos.log"
git status --porcelain > "$DIR/git-status-antes.txt"
if [ "$COV" = 1 ]; then
  echo "\$ $PY -m coverage erase --rcfile=$RC" >> "$DIR/comandos.log"
  $PY -m coverage erase --rcfile=$RC >> "$DIR/comandos.log" 2>&1; echo "saida=$?" >> "$DIR/comandos.log"
  CMD="$PY -m coverage run --rcfile=$RC -m pytest -p no:cacheprovider -rA --junitxml=$DIR/junit.xml $EXTRA $SEL"
else
  CMD="$PY -m pytest -p no:cacheprovider -rA --junitxml=$DIR/junit.xml $EXTRA $SEL"
fi
echo "\$ $CMD" >> "$DIR/comandos.log"
INI=$(date '+%Y-%m-%d %H:%M:%S %z'); S=$(date +%s)
eval "$CMD" > "$DIR/pytest-stdout.log" 2> "$DIR/pytest-stderr.log"; RC_RUN=$?
FIM=$(date '+%Y-%m-%d %H:%M:%S %z'); E=$(date +%s)
{ echo "inicio: $INI"; echo "fim: $FIM"; echo "duracao_s: $((E-S))"; echo "codigo_saida_pytest: $RC_RUN"; } >> "$DIR/comandos.log"
echo $RC_RUN > "$DIR/exit-code.txt"
if [ "$COV" = 1 ]; then
  $PY -m coverage json --rcfile=$RC -o "$DIR/coverage.json" >> "$DIR/comandos.log" 2>&1; echo "\$ coverage json -> saida=$?" >> "$DIR/comandos.log"
  $PY -m coverage report --rcfile=$RC > "$DIR/coverage-report.txt" 2>&1; echo "\$ coverage report -> saida=$?" >> "$DIR/comandos.log"
  if [ "$HTML" = 1 ]; then
    $PY -m coverage html --rcfile=$RC -d docs/experimento-ia/evidencias/etapa-2/html >> "$DIR/comandos.log" 2>&1; echo "\$ coverage html -> saida=$?" >> "$DIR/comandos.log"
  fi
  cp $RC "$DIR/coveragerc-usado"
  $PY -m coverage debug config --rcfile=$RC > "$DIR/coverage-debug-config.txt" 2>&1
  $PY -I docs/experimento-ia/evidencias/scripts/agregar_cobertura.py "$DIR/coverage.json" docs/experimento-ia/evidencias/config/escopo-producao-arquivos.txt "$DIR" > "$DIR/agregado.txt" 2>&1; echo "\$ agregador -> saida=$?" >> "$DIR/comandos.log"
fi
git status --porcelain > "$DIR/git-status-depois.txt"
echo "fim script: $(date '+%Y-%m-%d %H:%M:%S %z')" >> "$DIR/comandos.log"
