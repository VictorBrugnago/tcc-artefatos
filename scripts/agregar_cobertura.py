"""Agrega um coverage.json em metricas por modulo e totais.

Uso: python -I agregar_cobertura.py <coverage.json> <escopo.txt> [<dir_saida>]
Gera <dir_saida>/metricas-modulo.csv (padrao: diretorio do JSON) e imprime o agregado.
Linhas: covered_lines / num_statements. Ramos: covered_branches / num_branches.
Denominador 0 -> "nao_aplicavel". Totais = soma dos numeradores / soma dos denominadores.
"""
import csv
import json
import sys
from pathlib import Path

NA = "nao_aplicavel"


def pct(num, den):
    return NA if den == 0 else f"{100.0 * num / den:.2f}"


def norm(p):
    p = p.replace("\\", "/")
    return p[2:] if p.startswith("./") else p


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    jpath, escopo = Path(argv[1]), Path(argv[2])
    out = Path(argv[3]) if len(argv) > 3 else jpath.parent
    data = json.loads(jpath.read_text(encoding="utf-8"))
    rows = []
    sl = el = sb = eb = 0
    for arq in sorted(data["files"], key=norm):
        s = data["files"][arq]["summary"]
        cl, nl = s["covered_lines"], s["num_statements"]
        cb, nb = s.get("covered_branches", 0), s.get("num_branches", 0)
        rows.append([norm(arq), cl, nl, pct(cl, nl), cb, nb, pct(cb, nb)])
        sl += cl; el += nl; sb += cb; eb += nb
    csv_path = out / "metricas-modulo.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["arquivo", "linhas_cobertas", "linhas_elegiveis", "pct_linhas",
                    "ramos_cobertos", "ramos_elegiveis", "pct_ramos"])
        w.writerows(rows)
    print(f"entrada: {jpath}")
    print(f"csv: {csv_path} ({len(rows)} arquivos)")
    print(f"linhas: {sl}/{el} = {pct(sl, el)}%")
    print(f"ramos: {sb}/{eb} = {pct(sb, eb)}%")
    t = data["totals"]
    print(f"percentual_padrao_coverage (linhas+ramos): {t['percent_covered']:.4f} "
          f"(display {t.get('percent_covered_display')}) "
          f"[json: covered_lines={t['covered_lines']} num_statements={t['num_statements']} "
          f"covered_branches={t.get('covered_branches')} num_branches={t.get('num_branches')}]")
    ok_json = (t["covered_lines"], t["num_statements"], t.get("covered_branches"), t.get("num_branches")) == (sl, el, sb, eb)
    print(f"soma_por_arquivo_igual_totals_json: {ok_json}")
    esperado = {norm(l.strip()) for l in escopo.read_text(encoding="utf-8").splitlines()
                if l.strip() and not l.lstrip().startswith("#")}
    obtido = {r[0] for r in rows}
    falta, sobra = sorted(esperado - obtido), sorted(obtido - esperado)
    print(f"escopo: esperado={len(esperado)} json={len(obtido)} identico={not falta and not sobra}")
    for a in falta: print(f"  FALTA no json: {a}")
    for a in sobra: print(f"  SOBRA no json: {a}")
    zero = [r[0] for r in rows if r[3] == "0.00"]
    print(f"arquivos com 0% de linhas ({len(zero)}): {', '.join(zero) if zero else '-'}")
    com = sorted([r for r in rows if r[3] != NA], key=lambda r: (float(r[3]), r[0]))[:5]
    print("5 menores pct_linhas (excluindo nao_aplicavel):")
    for r in com: print(f"  {r[0]}: {r[1]}/{r[2]} = {r[3]}%")
    return 0 if ok_json and not falta and not sobra else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
