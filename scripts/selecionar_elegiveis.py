"""Gera a lista de candidatos elegíveis da F2 por lote (protocolo.md, seção 4)."""
import csv
ORIG = "docs/experimento-ia/evidencias/etapa-1/lacunas/comportamentos-candidatos.csv"
OUT = "docs/experimento-ia/evidencias/etapa-2/selecao/candidatos-elegiveis.csv"
LOTES = [("L1", ["src/presentation/visual_algorithms.py", "src/presentation/stats_formatter.py"]),
         ("L2", ["src/utils/privacy.py", "src/utils/helpers.py", "src/utils/decorators.py"]),
         ("L3", ["src/core/repository_filter.py", "src/core/display_settings.py"]),
         ("L4", ["src/themes/loader.py", "src/presentation/svg_template.py"]),
         ("L5", ["src/generators/commit_calendar.py", "src/generators/stats_history.py"]),
         ("L6", ["api/models/requests.py", "api/services/notification_dispatcher.py", "api/deps/token_scope.py"])]
r = list(csv.DictReader(open(ORIG, encoding="utf-8")))
out = []
for lote, mods in LOTES:
    for x in r:
        m = x["modulo"].replace("\\", "/")
        if m in mods and x["prioridade"] == "A" and x["ambiguidade"] == "nao" and x["fonte_expectativa"] in ("contrato", "caracterizacao"):
            out.append({"lote": lote, "elegibilidade": "principal" if x["fonte_expectativa"] == "contrato" else "complemento", **x})
with open(OUT, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
from collections import Counter
print(Counter((o["lote"], o["elegibilidade"]) for o in out))
