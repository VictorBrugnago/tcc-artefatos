"""Preenche id_revisado/observacao do manifesto-testes.csv a partir de evidencias/etapa-3/revisao/mapa-O-R.csv."""
import csv
M = "docs/experimento-ia/manifesto-testes.csv"
mapa = {r["test_id_O"].strip(): r for r in csv.DictReader(open("docs/experimento-ia/evidencias/etapa-3/revisao/mapa-O-R.csv", encoding="utf-8-sig"))}
rows = list(csv.DictReader(open(M, encoding="utf-8"))); h = list(rows[0].keys()); n = 0
for x in rows:
    m = mapa.get(x["node_id"])
    if m:
        x["id_revisado"] = m["test_id_R"].strip()
        x["observacao"] = (f"R: revisado ({m['Did']})" if m[[k for k in m if k.startswith("alterado")][0]].strip() == "sim" else "R: inalterado"); n += 1
w = csv.DictWriter(open(M, "w", newline="", encoding="utf-8"), fieldnames=h); w.writeheader(); w.writerows(rows)
print(n, "mapeados;", sum(1 for x in rows if "revisado (" in x["observacao"]), "revisados")
