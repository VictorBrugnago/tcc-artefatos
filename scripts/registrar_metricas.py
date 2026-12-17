"""Acrescenta a docs/experimento-ia/metricas.csv as linhas (total e por módulo) de uma rodada.
Uso: python -I registrar_metricas.py <fase> <rodada> <suite> <coverage.json> <metricas.csv> [config]
"""
import csv, json, os, sys

fase, rodada, suite, jpath, out = sys.argv[1:6]
cfg = sys.argv[6] if len(sys.argv) > 6 else "coveragerc-v1"
d = json.load(open(jpath, encoding="utf-8"))
ev = os.path.relpath(jpath, os.path.dirname(out)).replace("\\", "/")
hdr = ["fase", "rodada", "suite", "escopo", "tipo_metrica", "numerador", "denominador", "unidade", "percentual", "versao_config", "evidencia"]
novo = not os.path.exists(out)

def pct(n, dd):
    return f"{100 * n / dd:.2f}" if dd else "nao_aplicavel"

rows = []
t = d["totals"]
for esc, s in [("TOTAL", t)] + sorted((k.replace("\\", "/"), v["summary"]) for k, v in d["files"].items()):
    rows.append([fase, rodada, suite, esc, "linhas", s["covered_lines"], s["num_statements"], "linhas", pct(s["covered_lines"], s["num_statements"]), cfg, ev])
    rows.append([fase, rodada, suite, esc, "ramos", s["covered_branches"], s["num_branches"], "ramos", pct(s["covered_branches"], s["num_branches"]), cfg, ev])
rows.insert(2, [fase, rodada, suite, "TOTAL", "padrao_coverage_linhas+ramos", t["covered_lines"] + t["covered_branches"], t["num_statements"] + t["num_branches"], "itens", pct(t["covered_lines"] + t["covered_branches"], t["num_statements"] + t["num_branches"]), cfg, ev])
with open(out, "a", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    if novo:
        w.writerow(hdr)
    w.writerows(rows)
print(len(rows), "linhas gravadas")
