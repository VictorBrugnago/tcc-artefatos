"""Comparação pareada de duas suítes sobre o conjunto congelado (mesmo denominador)."""
import csv, sys, collections as c
a, b = sys.argv[1], sys.argv[2]
ra = {x["id"]: x for x in csv.DictReader(open(a, encoding="utf-8"))}
rb = {x["id"]: x for x in csv.DictReader(open(b, encoding="utf-8"))}
cls = lambda x: x.get("classe") or x.get("classificacao")
validas = {"detectado", "sobrevivente", "timeout"}
comum = [i for i in ra if cls(ra[i]) in validas and cls(rb[i]) in validas]
tab = c.Counter((cls(ra[i]) == "detectado", cls(rb[i]) == "detectado") for i in comum)
print("mutantes validos em ambas:", len(comum))
print("detectado A:", sum(v for k, v in tab.items() if k[0]), "| detectado B:", sum(v for k, v in tab.items() if k[1]))
print("ambos:", tab[(True, True)], "| so A:", tab[(True, False)], "| so B:", tab[(False, True)], "| nenhum:", tab[(False, False)])
print("excluidos:", {i: (cls(ra[i]), cls(rb[i])) for i in ra if i not in comum})
