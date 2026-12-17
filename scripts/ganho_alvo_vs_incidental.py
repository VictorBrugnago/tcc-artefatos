"""Separa o ganho de cobertura O -> O+N entre módulos-alvo dos lotes e módulos atingidos incidentalmente (import)."""
import csv, json
ALVO = {"src/presentation/visual_algorithms.py", "src/presentation/stats_formatter.py", "src/utils/privacy.py", "src/utils/helpers.py",
        "src/utils/decorators.py", "src/core/repository_filter.py", "src/core/display_settings.py", "src/themes/loader.py",
        "src/presentation/svg_template.py", "src/generators/commit_calendar.py", "src/generators/stats_history.py",
        "api/models/requests.py", "api/services/notification_dispatcher.py", "api/deps/token_scope.py"}
r = list(csv.DictReader(open("docs/experimento-ia/evidencias/etapa-2/final/comparacao-O-vs-OmaisN.csv", encoding="utf-8")))
out = {"alvo": [0, 0], "incidental": [0, 0]}
for x in r:
    k = "alvo" if x["arquivo"].replace("\\", "/") in ALVO else "incidental"
    out[k][0] += int(x["delta_linhas"]); out[k][1] += int(x["delta_ramos"])
tot = [out["alvo"][i] + out["incidental"][i] for i in range(2)]
for k, (l, b) in out.items():
    print(f"{k}: +{l} linhas ({100*l/tot[0]:.1f}% do ganho), +{b} ramos ({100*b/tot[1]:.1f}% do ganho)")
print("total:", tot)
d = json.load(open("docs/experimento-ia/evidencias/etapa-2/final/N-so/coverage.json"))["files"]
