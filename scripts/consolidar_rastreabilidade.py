"""Concatena evidencias/etapa-2/L*/rastreabilidade-lote.csv em docs/experimento-ia/rastreabilidade.csv."""
import csv, glob
rows, hdr = [], None
for f in sorted(glob.glob("docs/experimento-ia/evidencias/etapa-*/L*/rastreabilidade-lote.csv")):
    r = list(csv.DictReader(open(f, encoding="utf-8")))
    hdr = hdr or (["lote"] + list(r[0].keys()))
    lote = f.replace("\\", "/").split("/")[-2]
    rows += [{"lote": lote, **x} for x in r]
with open("docs/experimento-ia/rastreabilidade.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=hdr, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
print(len(rows), "linhas")
