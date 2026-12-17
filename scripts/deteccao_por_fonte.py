"""Para mutantes detectados só por O+N, verifica se algum teste de N 'contrato' falhou (vs só 'caracterizacao')."""
import csv, re, collections as c
fonte = {r["teste_id"].split("[")[0]: r["fonte_expectativa"] for r in csv.DictReader(open("docs/experimento-ia/rastreabilidade.csv", encoding="utf-8"))}
M = "docs/experimento-ia/evidencias/etapa-2/mutacao/"
ro = {x["id"]: x for x in csv.DictReader(open(M + "resultados-O.csv", encoding="utf-8"))}
rn = {x["id"]: x for x in csv.DictReader(open(M + "resultados-O+N.csv", encoding="utf-8"))}
cnt = c.Counter(); semfonte = set()
for i, x in rn.items():
    if x["classe"] == "detectado" and ro[i]["classe"] in ("sobrevivente", "timeout"):
        fs = set()
        for f in re.findall(r"::(test_C\d+\w*?)(?:\[|;|$|\s)", x["testes_falhos"]):
            k = fonte.get(f)
            if k is None: semfonte.add(f)
            fs.add(k)
        cnt["contrato" if "contrato" in fs else ("caracterizacao" if "caracterizacao" in fs else "?")] += 1
print("detectados só por O+N, por fonte do teste que detectou:", dict(cnt))
print("funções sem mapeamento:", sorted(semfonte)[:10])
