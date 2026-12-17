"""Gera docs/experimento-ia/deteccao-defeitos.csv a partir dos resultados por suíte (F2: O, O+N; F3: R, R+N quando existirem)."""
import csv, os
M2 = "docs/experimento-ia/evidencias/etapa-2/mutacao/"; M3 = "docs/experimento-ia/evidencias/etapa-3/mutacao/"
man = list(csv.DictReader(open(M2 + "mutantes.csv", encoding="utf-8")))
suites = [("O", M2 + "resultados-O.csv"), ("O+N", M2 + "resultados-O+N.csv"), ("R", M3 + "resultados-R.csv"), ("R+N", M3 + "resultados-R+N.csv")]
res = {s: {x["id"]: x for x in csv.DictReader(open(p, encoding="utf-8"))} for s, p in suites if os.path.exists(p)}
hdr = ["id", "tipo_defeito", "origem", "modulo", "linha", "operador", "original", "mutado"] + [f"classe_{s}" for s in res] + [f"testes_falhos_{s}" for s in res]
with open("docs/experimento-ia/deteccao-defeitos.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(hdr)
    for m in man:
        w.writerow([m["id"], "mutacao_congelada", "introduzido_para_o_experimento", m["modulo"], m["linha"], m["operador"], m["original"], m["mutado"]]
                   + [res[s][m["id"]]["classe"] for s in res] + [res[s][m["id"]]["testes_falhos"] for s in res])
print(len(man), "linhas;", "suites:", list(res))
