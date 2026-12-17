#!/usr/bin/env python
"""Mutacao por script proprio (F2-T5, especificacao v1.0).

Subcomandos:
  gerar     monta a populacao de mutantes e sorteia a amostra congelada.
  validar   aplica cada patch numa worktree temporaria (git apply + compile) e revert.
  executar  roda uma suite contra cada mutante (worktree temporaria fora do repositorio).
  resumir   gera o indice de deteccao (resumo.md) por suite, modulo e operador.

Somente biblioteca padrao. Versao do script = SHA-256 do arquivo.
Uso (a partir da raiz do repositorio):
  python docs/experimento-ia/evidencias/scripts/mutacao.py gerar
"""
from __future__ import annotations

import argparse
import ast
import bisect
import csv
import difflib
import hashlib
import io
import json
import os
import random
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
import tokenize
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[4]
DIR_MUT = RAIZ / "docs" / "experimento-ia" / "evidencias" / "etapa-2" / "mutacao"
COVERAGE_JSON = (RAIZ / "docs" / "experimento-ia" / "evidencias" / "etapa-2" / "final"
                 / "OmaisN-01" / "coverage.json")
REF_PADRAO = "N-congelado"
SEMENTE = 20261125
MAX_AMOSTRA = 400
TIMEOUT_S = 60
EXCLUIDOS_MODULOS = {"src/core/mock_stats.py", "src/core/graphql_queries.py"}
NOMES_LOG = {"logger", "logging", "log", "_logger", "_log", "LOGGER"}
OPERADORES = ["ROR", "AOR", "LCR", "UOI", "CRP", "RET", "EXC", "COND"]
CAMPOS_CSV = ["id", "modulo", "linha", "coluna", "operador", "original", "mutado",
              "sha256_diff", "compila"]
CLASSES = ["detectado", "morto_na_coleta", "sobrevivente", "timeout", "invalido",
           "equivalente_confirmado", "inconclusivo"]

# ----------------------------------------------------------------------------
# utilidades
# ----------------------------------------------------------------------------


def agora() -> str:
    return datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def registrar_log(caminho: Path, texto: str) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with open(caminho, "a", encoding="utf-8", newline="\n") as f:
        f.write(texto.rstrip("\n") + "\n")


def git(args: list[str], cwd: Path = RAIZ, check: bool = True) -> subprocess.CompletedProcess:
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} falhou ({r.returncode}): "
                           f"{r.stderr.decode('utf-8', 'replace')}")
    return r


def fonte_do_commit(ref: str, caminho: str) -> str:
    """Conteudo do arquivo no commit congelado (LF, como no indice), sem traduzir EOL."""
    return git(["show", f"{ref}:{caminho}"]).stdout.decode("utf-8")


def dividir_linhas(texto: str) -> list[str]:
    return re.findall(r"[^\r\n]*(?:\r\n|\r|\n)|[^\r\n]+", texto)


def curto(s: str, n: int = 200) -> str:
    s = s.replace("\\", "\\\\").replace("\r", "\\r").replace("\n", "\\n")
    return s if len(s) <= n else s[: n - 3] + "..."


# ----------------------------------------------------------------------------
# geracao de mutantes
# ----------------------------------------------------------------------------


@dataclass(frozen=True)
class Ponto:
    operador: str
    ini: int          # offset de caractere no texto-fonte
    fim: int
    repl: str
    linha: int        # linha (1-based) do inicio da mutacao
    coluna: int       # coluna (0-based, em caracteres)
    original: str


class Mutador:
    """Percorre o AST e emite pontos de mutacao (substituicoes textuais por posicao)."""

    def __init__(self, fonte: str, executadas: set[int]):
        self.src = fonte
        self.executadas = executadas
        self.linhas = dividir_linhas(fonte)
        self.inicio_linha = [0]
        for ln in self.linhas:
            self.inicio_linha.append(self.inicio_linha[-1] + len(ln))
        self.tokens = [
            t for t in tokenize.generate_tokens(io.StringIO(fonte).readline)
            if t.type not in (tokenize.NL, tokenize.COMMENT, tokenize.NEWLINE,
                              tokenize.INDENT, tokenize.DEDENT)
        ]
        self.pos_tokens = [t.start for t in self.tokens]
        self.pontos: list[Ponto] = []
        self.nao_localizados = 0
        self.tokens_por_pos = {t.start: t for t in self.tokens}

    # --- posicoes -----------------------------------------------------------
    def _col_char(self, lineno: int, col_bytes: int) -> int:
        ln = self.linhas[lineno - 1]
        return len(ln.encode("utf-8")[:col_bytes].decode("utf-8"))

    def _abs(self, lineno: int, col_char: int) -> int:
        return self.inicio_linha[lineno - 1] + col_char

    def _span(self, node: ast.AST) -> tuple[int, int]:
        c1 = self._col_char(node.lineno, node.col_offset)
        c2 = self._col_char(node.end_lineno, node.end_col_offset)
        return self._abs(node.lineno, c1), self._abs(node.end_lineno, c2)

    def _lc(self, off: int) -> tuple[int, int]:
        i = bisect.bisect_right(self.inicio_linha, off) - 1
        return i + 1, off - self.inicio_linha[i]

    def _emit(self, op: str, ini: int, fim: int, repl: str, stmt_line: int) -> None:
        if stmt_line not in self.executadas:
            return
        linha, col = self._lc(ini)
        self.pontos.append(Ponto(op, ini, fim, repl, linha, col, self.src[ini:fim]))

    def _achar_operador(self, apos: ast.AST, ate: ast.AST, texto: str):
        """Primeiro token `texto` entre o fim de `apos` e o inicio de `ate`."""
        c = self._col_char(apos.end_lineno, apos.end_col_offset)
        fim_pos = (apos.end_lineno, c)
        lim = (ate.lineno, self._col_char(ate.lineno, ate.col_offset))
        i = bisect.bisect_left(self.pos_tokens, fim_pos)
        while i < len(self.tokens):
            t = self.tokens[i]
            if t.start >= lim:
                break
            if t.string == texto:
                return i
            if t.string != ")":
                # algo inesperado entre os operandos; continua procurando ate o limite
                pass
            i += 1
        return None

    # --- visitas ------------------------------------------------------------
    def rodar(self, arvore: ast.Module) -> None:
        self._corpo(arvore.body, 0, arvore)

    def _eh_docstring(self, stmt: ast.stmt) -> bool:
        return (isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant)
                and isinstance(stmt.value.value, str))

    def _corpo(self, stmts: list[ast.stmt], _l: int, dono: ast.AST) -> None:
        for i, s in enumerate(stmts):
            if i == 0 and isinstance(dono, (ast.Module, ast.ClassDef, ast.FunctionDef,
                                            ast.AsyncFunctionDef)) and self._eh_docstring(s):
                continue
            self._stmt(s)

    @staticmethod
    def _raiz_log(call: ast.Call) -> bool:
        f = call.func
        if not isinstance(f, ast.Attribute):
            return False
        v = f.value
        while isinstance(v, ast.Attribute):
            if v.attr in NOMES_LOG and isinstance(v.value, ast.Name) and v.value.id == "self":
                return True
            v = v.value
        return isinstance(v, ast.Name) and v.id in NOMES_LOG

    def _stmt(self, s: ast.stmt) -> None:
        linha = s.lineno
        if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if getattr(s, "decorator_list", None):
                linha = min([linha] + [d.lineno for d in s.decorator_list])
            if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef)) and s.name == "__repr__":
                return
            for d in s.decorator_list:
                self._expr(d, linha)
            if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef)):
                a = s.args
                for d in a.defaults + [x for x in a.kw_defaults if x is not None]:
                    self._expr(d, linha)
            else:
                for b in s.bases:
                    self._expr(b, linha)
                for k in s.keywords:
                    self._expr(k.value, linha)
            self._corpo(s.body, linha, s)
            return
        if isinstance(s, ast.Expr) and isinstance(s.value, ast.Call) and self._raiz_log(s.value):
            return  # logging fora
        if isinstance(s, ast.Return):
            if s.value is not None and not (isinstance(s.value, ast.Constant)
                                            and s.value.value is None):
                ini, fim = self._span(s)
                self._emit("RET", ini, fim, "return None", linha)
            if s.value is not None:
                self._expr(s.value, linha)
            return
        if isinstance(s, ast.Raise):
            ini, fim = self._span(s)
            self._emit("EXC", ini, fim, "pass", linha)
            for e in (s.exc, s.cause):
                if e is not None:
                    self._expr(e, linha)
            return
        if isinstance(s, (ast.If, ast.While)):
            ini, fim = self._span(s.test)
            self._emit("COND", ini, fim, f"not ({self.src[ini:fim]})", linha)
            self._expr(s.test, linha)
            self._corpo(s.body, linha, s)
            self._corpo(s.orelse, linha, s)
            return
        if isinstance(s, ast.AnnAssign):  # anotacao fora; valor dentro
            if s.value is not None:
                self._expr(s.value, linha)
            return
        # demais instrucoes: expressoes diretas e blocos aninhados
        for campo, valor in ast.iter_fields(s):
            if isinstance(valor, list):
                if valor and isinstance(valor[0], ast.stmt):
                    self._corpo(valor, linha, s)
                else:
                    for item in valor:
                        self._filho(item, linha)
            else:
                self._filho(valor, linha)

    def _filho(self, item, linha: int) -> None:
        if isinstance(item, ast.expr):
            self._expr(item, linha)
        elif isinstance(item, ast.stmt):
            self._stmt(item)
        elif isinstance(item, ast.excepthandler):
            if item.type is not None:
                self._expr(item.type, item.lineno)
            self._corpo(item.body, item.lineno, item)
        elif isinstance(item, (ast.withitem, ast.alias, ast.comprehension, ast.keyword,
                               ast.match_case)):
            for _, v in ast.iter_fields(item):
                if isinstance(v, list):
                    for x in v:
                        self._filho(x, linha)
                else:
                    self._filho(v, linha)
        elif isinstance(item, list):
            for x in item:
                self._filho(x, linha)

    def _expr(self, e: ast.expr, linha: int) -> None:
        if isinstance(e, ast.Call) and self._raiz_log(e):
            return
        if isinstance(e, ast.Compare):
            self._ror(e, linha)
        elif isinstance(e, ast.BinOp):
            self._aor(e, linha)
        elif isinstance(e, ast.BoolOp):
            self._lcr(e, linha)
        elif isinstance(e, ast.UnaryOp) and isinstance(e.op, ast.Not):
            self._uoi(e, linha)
        elif isinstance(e, ast.Constant):
            self._crp(e, linha)
        for _, v in ast.iter_fields(e):
            if isinstance(v, list):
                for x in v:
                    self._filho(x, linha)
            else:
                self._filho(v, linha)

    # --- operadores ---------------------------------------------------------
    _ROR = {
        ast.Lt: ("<", "<="), ast.LtE: ("<=", "<"), ast.Gt: (">", ">="), ast.GtE: (">=", ">"),
        ast.Eq: ("==", "!="), ast.NotEq: ("!=", "=="), ast.Is: ("is", "is not"),
        ast.IsNot: ("is not", "is"), ast.In: ("in", "not in"), ast.NotIn: ("not in", "in"),
    }

    def _ror(self, e: ast.Compare, linha: int) -> None:
        esq = [e.left] + e.comparators[:-1]
        for op, a, b in zip(e.ops, esq, e.comparators):
            orig, novo = self._ROR[type(op)]
            self._emit_tokens("ROR", a, b, orig, novo, linha)

    def _emit_tokens(self, cod: str, a: ast.AST, b: ast.AST, orig: str, novo: str,
                     linha: int) -> None:
        partes = orig.split()
        i = self._achar_operador(a, b, partes[0])
        if i is None:
            self.nao_localizados += 1
            return
        t0 = self.tokens[i]
        t1 = t0
        if len(partes) == 2:
            if i + 1 >= len(self.tokens) or self.tokens[i + 1].string != partes[1]:
                self.nao_localizados += 1
                return
            t1 = self.tokens[i + 1]
        ini = self._abs(*t0.start)
        fim = self._abs(*t1.end)
        if self.src[ini:fim].split() != partes:
            self.nao_localizados += 1
            return
        self._emit(cod, ini, fim, novo, linha)

    _AOR = {ast.Add: ("+", "-"), ast.Sub: ("-", "+"), ast.Mult: ("*", "/"),
            ast.Div: ("/", "*"), ast.FloorDiv: ("//", "/"), ast.Mod: ("%", "*")}

    @staticmethod
    def _nao_numerico(n: ast.AST) -> bool:
        if isinstance(n, ast.Constant) and isinstance(n.value, (str, bytes)):
            return True
        return isinstance(n, (ast.JoinedStr, ast.List, ast.Tuple, ast.Set, ast.Dict,
                              ast.ListComp, ast.SetComp, ast.DictComp))

    def _aor(self, e: ast.BinOp, linha: int) -> None:
        par = self._AOR.get(type(e.op))
        if par is None or self._nao_numerico(e.left) or self._nao_numerico(e.right):
            return
        self._emit_tokens("AOR", e.left, e.right, par[0], par[1], linha)

    def _lcr(self, e: ast.BoolOp, linha: int) -> None:
        orig, novo = ("and", "or") if isinstance(e.op, ast.And) else ("or", "and")
        for a, b in zip(e.values[:-1], e.values[1:]):
            self._emit_tokens("LCR", a, b, orig, novo, linha)

    def _uoi(self, e: ast.UnaryOp, linha: int) -> None:
        ini, _ = self._span(e)
        if self.src[ini:ini + 3] != "not":
            self.nao_localizados += 1
            return
        fim = ini + 3
        while fim < len(self.src) and self.src[fim] in " \t":
            fim += 1
        self._emit("UOI", ini, fim, "", linha)

    def _crp(self, e: ast.Constant, linha: int) -> None:
        v = e.value
        ini, fim = self._span(e)
        if isinstance(v, bool):
            self._emit("CRP", ini, fim, "False" if v else "True", linha)
        elif isinstance(v, int):
            txt = self.src[ini:fim]
            if re.fullmatch(r"[0-9_]+|0[xXoObB][0-9a-fA-F_]+", txt):
                self._emit("CRP", ini, fim, str(v + 1), linha)


def gerar_mutantes_modulo(ref: str, caminho: str, executadas: set[int]):
    """Retorna (fonte, lista de (Ponto, mutado_src, compila), nao_localizados)."""
    fonte = fonte_do_commit(ref, caminho)
    arvore = ast.parse(fonte, filename=caminho)
    m = Mutador(fonte, executadas)
    m.rodar(arvore)
    vistos = set()
    saida = []
    for p in sorted(m.pontos, key=lambda p: (p.ini, p.fim, p.operador, p.repl)):
        chave = (p.ini, p.fim, p.repl)
        if chave in vistos:
            continue
        vistos.add(chave)
        mutado = fonte[:p.ini] + p.repl + fonte[p.fim:]
        try:
            compile(mutado, caminho, "exec", dont_inherit=True)
            ok = True
        except (SyntaxError, ValueError, RecursionError, MemoryError):
            ok = False
        saida.append((p, mutado, ok))
    return fonte, saida, m.nao_localizados


def diff_unificado(caminho: str, antes: str, depois: str) -> bytes:
    a = dividir_linhas(antes)
    b = dividir_linhas(depois)
    out = []
    for ln in difflib.unified_diff(a, b, fromfile=f"a/{caminho}", tofile=f"b/{caminho}", n=3,
                                   lineterm="\n"):
        if ln.endswith(("\n", "\r")):
            out.append(ln)
        else:
            out.append(ln + "\n\\ No newline at end of file\n")
    return "".join(out).encode("utf-8")


def alocar(contagens: dict[str, int], maximo: int) -> dict[str, int]:
    total = sum(contagens.values())
    if total <= maximo:
        return dict(contagens)
    mods = sorted(contagens)
    quota = {m: maximo * contagens[m] / total for m in mods}
    base = {m: min(contagens[m], max(1, int(quota[m]))) for m in mods}
    while sum(base.values()) > maximo:  # minimo 1 estourou: tira do maior estrato
        m = max((m for m in mods if base[m] > 1), key=lambda m: (base[m], m))
        base[m] -= 1
    while sum(base.values()) < maximo:  # maiores restos
        cand = [m for m in mods if base[m] < contagens[m]]
        m = max(cand, key=lambda m: (quota[m] - base[m], contagens[m], m))
        base[m] += 1
    return base


def alvos_da_cobertura() -> dict[str, set[int]]:
    dados = json.loads(COVERAGE_JSON.read_text(encoding="utf-8"))
    alvos = {}
    for caminho, info in dados["files"].items():
        c = caminho.replace("\\", "/")
        if info["summary"]["covered_lines"] > 0 and c not in EXCLUIDOS_MODULOS:
            alvos[c] = set(info["executed_lines"])
    return dict(sorted(alvos.items()))


def cmd_gerar(args) -> int:
    saida = Path(args.saida)
    saida.mkdir(parents=True, exist_ok=True)
    registrar_log(saida / "comandos.log", f"[{agora()}] gerar ref={args.ref} semente={SEMENTE} "
                  f"max={MAX_AMOSTRA}")
    alvos = alvos_da_cobertura()
    populacao: dict[str, list] = {}
    nao_loc = {}
    for caminho, execs in alvos.items():
        fonte, muts, nl = gerar_mutantes_modulo(args.ref, caminho, execs)
        populacao[caminho] = [(fonte, *t) for t in muts]
        nao_loc[caminho] = nl
    contagens = {m: len(v) for m, v in populacao.items() if v}
    sem_mutantes = [m for m, v in populacao.items() if not v]
    aloc = alocar(contagens, MAX_AMOSTRA)
    rng = random.Random(SEMENTE)
    amostra = []  # (modulo, fonte, ponto, mutado, ok)
    for m in sorted(contagens):
        idx = sorted(rng.sample(range(len(populacao[m])), aloc[m]))
        amostra += [(m, *populacao[m][i]) for i in idx]
    # ids sequenciais em ordem (modulo, posicao)
    amostra.sort(key=lambda t: (t[0], t[2].ini, t[2].operador))
    dd = saida / "diffs"
    if dd.exists():
        shutil.rmtree(dd)
    dd.mkdir()
    linhas_csv = []
    for n, (m, fonte, p, mutado, ok) in enumerate(amostra, 1):
        mid = f"M{n:03d}"
        patch = diff_unificado(m, fonte, mutado)
        (dd / f"{mid}.patch").write_bytes(patch)
        linhas_csv.append({
            "id": mid, "modulo": m, "linha": p.linha, "coluna": p.coluna,
            "operador": p.operador, "original": curto(p.original), "mutado": curto(p.repl),
            "sha256_diff": sha256_bytes(patch), "compila": "sim" if ok else "nao"})
    with open(saida / "mutantes.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS_CSV, lineterminator="\n")
        w.writeheader()
        w.writerows(linhas_csv)
    escrever_populacao(saida / "populacao.txt", args.ref, alvos, populacao, nao_loc,
                       sem_mutantes, amostra, aloc)
    print(f"populacao={sum(contagens.values())} amostra={len(amostra)} "
          f"modulos_alvo={len(contagens)} invalidos_na_amostra="
          f"{sum(1 for t in amostra if not t[4])}")
    registrar_log(saida / "comandos.log", f"[{agora()}] gerar concluido "
                  f"populacao={sum(contagens.values())} amostra={len(amostra)}")
    return 0


def escrever_populacao(caminho, ref, alvos, populacao, nao_loc, sem_mut, amostra, aloc):
    L = []
    pop_ops = Counter(p.operador for v in populacao.values() for (_, p, _, _) in v)
    pop_inv = sum(1 for v in populacao.values() for (_, _, _, ok) in v if not ok)
    pop_total = sum(len(v) for v in populacao.values())
    am_ops = Counter(t[2].operador for t in amostra)
    am_inv = sum(1 for t in amostra if not t[4])
    L.append("# Populacao e amostra de mutantes (F2-T5a)")
    L.append(f"referencia={ref} semente={SEMENTE} maximo_amostra={MAX_AMOSTRA}")
    L.append(f"fonte dos alvos={COVERAGE_JSON.relative_to(RAIZ).as_posix()}")
    L.append(f"modulos com covered_lines>0 (exceto exclusoes)={len(alvos)}; "
             f"com ao menos 1 mutante={sum(1 for v in populacao.values() if v)}")
    if sem_mut:
        L.append("modulos-alvo sem mutante possivel: " + ", ".join(sem_mut))
    L.append("")
    L.append(f"POPULACAO total={pop_total} invalidos(compile)={pop_inv}")
    L.append(f"AMOSTRA total={len(amostra)} invalidos(compile)={am_inv}")
    L.append("pontos de operador nao localizados no texto (descartados)="
             f"{sum(nao_loc.values())}")
    L.append("")
    L.append("## Por operador (populacao / amostra)")
    for op in OPERADORES:
        L.append(f"{op:5s} {pop_ops.get(op, 0):6d} {am_ops.get(op, 0):6d}")
    L.append(f"{'TOTAL':5s} {pop_total:6d} {len(amostra):6d}")
    L.append("")
    L.append("## Por modulo (populacao / amostra) e operador na populacao | na amostra")
    am_mod = Counter(t[0] for t in amostra)
    cab = " ".join(f"{o:>4s}" for o in OPERADORES)
    L.append(f"{'modulo':45s} {'pop':>5s} {'amo':>5s} | {cab} | {cab}")
    for m in sorted(populacao):
        if not populacao[m]:
            continue
        po = Counter(p.operador for (_, p, _, _) in populacao[m])
        ao = Counter(t[2].operador for t in amostra if t[0] == m)
        a = " ".join(f"{po.get(o, 0):4d}" for o in OPERADORES)
        b = " ".join(f"{ao.get(o, 0):4d}" for o in OPERADORES)
        L.append(f"{m:45s} {len(populacao[m]):5d} {am_mod.get(m, 0):5d} | {a} | {b}")
    caminho.write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")


# ----------------------------------------------------------------------------
# worktree e execucao
# ----------------------------------------------------------------------------


class Worktree:
    def __init__(self, ref: str):
        self.ref = ref
        self.base = Path(tempfile.mkdtemp(prefix="leo-mut-"))
        self.wt = self.base / "wt"
        self.db = self.base / "db"

    def __enter__(self):
        git(["worktree", "add", "--detach", str(self.wt), self.ref])
        return self

    def __exit__(self, *exc):
        r = git(["worktree", "remove", "--force", str(self.wt)], check=False)
        git(["worktree", "prune"], check=False)
        shutil.rmtree(self.base, ignore_errors=True)
        if r.returncode != 0:
            print("aviso: worktree remove falhou: " + r.stderr.decode("utf-8", "replace"),
                  file=sys.stderr)

    def env(self) -> dict[str, str]:
        if self.db.exists():
            shutil.rmtree(self.db, ignore_errors=True)
        self.db.mkdir(parents=True)
        e = dict(os.environ)
        e["DATABASE_PATH"] = str(self.db / "stats.db")
        e["SNAPSHOTS_DB_PATH"] = str(self.db / "snapshots.db")
        e["WEBHOOKS_DB_PATH"] = str(self.db / "webhooks.db")
        e["PYTHONDONTWRITEBYTECODE"] = "1"  # evita .pyc obsoleto entre mutantes
        for k in ("COVERAGE_FILE", "COVERAGE_PROCESS_START", "COVERAGE_CORE"):
            e.pop(k, None)
        return e

    def aplicar(self, patch: Path) -> tuple[bool, str]:
        r = git(["apply", "--whitespace=nowarn", str(patch)], cwd=self.wt, check=False)
        return r.returncode == 0, r.stderr.decode("utf-8", "replace")

    def reverter(self) -> None:
        git(["checkout", "--", "."], cwd=self.wt)
        git(["clean", "-fdq"], cwd=self.wt, check=False)

    def limpo(self) -> bool:
        return git(["status", "--porcelain"], cwd=self.wt).stdout.strip() == b""


def rodar_pytest(wt: Worktree, seletor: list[str], timeout: int):
    cmd = [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-q", "--tb=line",
           "-rfE", *seletor]
    t0 = time.monotonic()
    p = subprocess.Popen(cmd, cwd=wt.wt, env=wt.env(), stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT)
    try:
        out, _ = p.communicate(timeout=timeout)
        estouro = False
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
        try:
            out, _ = p.communicate(timeout=15)
        except subprocess.TimeoutExpired:
            p.kill()
            out = b""
        estouro = True
    dur = time.monotonic() - t0
    return cmd, p.returncode, out.decode("utf-8", "replace"), dur, estouro


RE_FALHA = re.compile(r"^(FAILED|ERROR) (\S.*)$", re.M)


def classificar(codigo: int, saida: str, estouro: bool):
    """Retorna (classe, [ids de testes que falharam], nota)."""
    if estouro:
        return "timeout", [], ""
    falhos, coleta = [], []
    for tipo, resto in RE_FALHA.findall(saida):
        ident = resto.split(" - ", 1)[0].strip()
        if "::" in ident:
            falhos.append(ident)
        elif tipo == "ERROR":
            coleta.append(ident)
    if codigo == 0:
        return "sobrevivente", [], ""
    if codigo == 1:
        if falhos:
            return "detectado", falhos, ""
        return "inconclusivo", [], "exit 1 sem teste falho identificado"
    if codigo == 2 and ("during collection" in saida or coleta):
        return "morto_na_coleta", [], "erro de coleta: " + ";".join(coleta)[:200]
    return "inconclusivo", falhos, f"exit code inesperado {codigo}"


CAMPOS_RES = ["id", "modulo", "operador", "suite", "classe", "exit_code", "duracao_s",
              "n_falhos", "testes_falhos", "nota"]


def ler_csv(caminho: Path) -> list[dict]:
    with open(caminho, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def cmd_executar(args) -> int:
    dmut = Path(args.dir)
    mutantes = ler_csv(dmut / "mutantes.csv")
    if args.ids:
        pedidos = [x.strip() for x in args.ids.split(",") if x.strip()]
        mutantes = [m for m in mutantes if m["id"] in pedidos]
    if args.limite:
        mutantes = mutantes[: args.limite]
    saida = Path(args.saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    log = saida.parent / "comandos.log"
    seletor = shlex.split(args.seletor)
    feitos = set()
    if saida.exists():
        feitos = {r["id"] for r in ler_csv(saida)}
    pend = [m for m in mutantes if m["id"] not in feitos]
    registrar_log(log, f"[{agora()}] executar suite={args.suite} ref={args.ref} "
                  f"seletor='{args.seletor}' saida={saida.name} pendentes={len(pend)} "
                  f"ja_feitos={len(feitos)}")
    logs_dir = saida.parent / f"{saida.stem}-logs"
    logs_dir.mkdir(exist_ok=True)
    novo = not saida.exists()
    with Worktree(args.ref) as wt:
        # linha de base sem mutante: precisa passar 100%
        cmd, cod, out, dur, estouro = rodar_pytest(wt, seletor, 600)
        (saida.parent / f"{saida.stem}-baseline.log").write_text(
            f"$ {' '.join(cmd)}\ncwd={wt.wt}\ninicio_fim={agora()}\nsaida={cod}\n"
            f"duracao_s={dur:.2f}\n\n{out}", encoding="utf-8", newline="\n")
        registrar_log(log, f"[{agora()}] baseline sem mutante suite={args.suite} exit={cod} "
                      f"duracao_s={dur:.2f}")
        if cod != 0 or estouro:
            print("BASELINE FALHOU (exit %s); abortando sem rodar mutantes" % cod,
                  file=sys.stderr)
            return 3
        print(f"baseline ok em {dur:.1f}s; {len(pend)} mutantes pendentes")
        with open(saida, "a", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=CAMPOS_RES, lineterminator="\n")
            if novo:
                w.writeheader()
            for k, m in enumerate(pend, 1):
                base = dict(id=m["id"], modulo=m["modulo"], operador=m["operador"],
                            suite=args.suite)
                if m["compila"] != "sim":
                    w.writerow({**base, "classe": "invalido", "exit_code": "",
                                "duracao_s": "0", "n_falhos": 0, "testes_falhos": "",
                                "nota": "nao compila"})
                    f.flush()
                    continue
                if not wt.limpo():
                    wt.reverter()
                ok, err = wt.aplicar(dmut / "diffs" / f"{m['id']}.patch")
                if not ok:
                    w.writerow({**base, "classe": "inconclusivo", "exit_code": "",
                                "duracao_s": "0", "n_falhos": 0, "testes_falhos": "",
                                "nota": "git apply falhou: " + err.strip()[:150]})
                    f.flush()
                    wt.reverter()
                    continue
                try:
                    _, cod, out, dur, estouro = rodar_pytest(wt, seletor, TIMEOUT_S)
                finally:
                    wt.reverter()
                classe, falhos, nota = classificar(cod, out, estouro)
                (logs_dir / f"{m['id']}.log").write_text(out, encoding="utf-8", newline="\n")
                w.writerow({**base, "classe": classe, "exit_code": cod,
                            "duracao_s": f"{dur:.2f}", "n_falhos": len(falhos),
                            "testes_falhos": ";".join(falhos), "nota": nota})
                f.flush()
                print(f"[{k}/{len(pend)}] {m['id']} {m['operador']} {classe} {dur:.1f}s")
    registrar_log(log, f"[{agora()}] executar concluido suite={args.suite}")
    return 0


def cmd_validar(args) -> int:
    dmut = Path(args.dir)
    mutantes = ler_csv(dmut / "mutantes.csv")
    ok_check = ok_comp = 0
    problemas = []
    t0 = agora()
    with Worktree(args.ref) as wt:
        for m in mutantes:
            patch = dmut / "diffs" / f"{m['id']}.patch"
            if sha256_bytes(patch.read_bytes()) != m["sha256_diff"]:
                problemas.append(f"{m['id']}: sha256 do patch difere do manifesto")
            r = git(["apply", "--check", str(patch)], cwd=wt.wt, check=False)
            if r.returncode != 0:
                problemas.append(f"{m['id']}: git apply --check falhou: "
                                 f"{r.stderr.decode('utf-8', 'replace').strip()}")
                continue
            ok_check += 1
            ok, err = wt.aplicar(patch)
            if not ok:
                problemas.append(f"{m['id']}: git apply falhou: {err.strip()}")
                continue
            try:
                src = (wt.wt / m["modulo"]).read_text(encoding="utf-8")
                compile(src, m["modulo"], "exec", dont_inherit=True)
                if m["compila"] == "sim":
                    ok_comp += 1
                else:
                    problemas.append(f"{m['id']}: manifesto diz nao compila mas compilou")
            except SyntaxError:
                if m["compila"] == "sim":
                    problemas.append(f"{m['id']}: manifesto diz compila mas nao compila")
            finally:
                wt.reverter()
        limpo = wt.limpo()
    inval = sum(1 for m in mutantes if m["compila"] != "sim")
    txt = [f"validacao dos diffs ({t0} .. {agora()}) ref={args.ref}",
           f"mutantes no manifesto={len(mutantes)}",
           f"git apply --check ok={ok_check}",
           f"aplicados e compilados ok={ok_comp}",
           f"invalidos (compila=nao)={inval}",
           f"worktree limpa ao final={limpo}",
           f"problemas={len(problemas)}", *problemas]
    (dmut / "validacao-diffs.txt").write_text("\n".join(txt) + "\n", encoding="utf-8",
                                              newline="\n")
    print("\n".join(txt[:7]))
    return 0 if not problemas else 1


# ----------------------------------------------------------------------------
# resumo
# ----------------------------------------------------------------------------


def indice(det: int, sob: int, tmo: int) -> str:
    den = det + sob + tmo
    return f"{100 * det / den:.1f}%" if den else "n/a"


def tabela(titulo: str, chaves: list[str], linhas: list[dict], campo: str) -> list[str]:
    out = [f"### {titulo}", "",
           f"| {campo} | detectados | sobreviventes | timeouts | denominador | indice |",
           "|---|---:|---:|---:|---:|---:|"]
    for k in chaves:
        sub = [r for r in linhas if r[campo] == k]
        c = Counter(r["classe"] for r in sub)
        d, s, t = c["detectado"], c["sobrevivente"], c["timeout"]
        out.append(f"| {k} | {d} | {s} | {t} | {d + s + t} | {indice(d, s, t)} |")
    c = Counter(r["classe"] for r in linhas)
    d, s, t = c["detectado"], c["sobrevivente"], c["timeout"]
    out.append(f"| **total** | {d} | {s} | {t} | {d + s + t} | {indice(d, s, t)} |")
    return out + [""]


def cmd_resumir(args) -> int:
    dmut = Path(args.dir)
    mut = ler_csv(dmut / "mutantes.csv")
    equiv = {}
    arq_eq = dmut / "equivalentes.csv"  # id,justificativa (preenchido pelo coordenador)
    if arq_eq.exists():
        equiv = {r["id"]: r["justificativa"] for r in ler_csv(arq_eq)}
    L = ["# Resumo da mutacao (gerado por mutacao.py resumir)", "",
         f"gerado em {agora()}; mutantes no manifesto={len(mut)}; "
         f"equivalentes confirmados={len(equiv)}", "",
         "Indice = detectados / (detectados + sobreviventes + timeouts); fora do denominador: "
         "invalidos, mortos na coleta, equivalentes confirmados e inconclusivos.", ""]
    suites = sorted(p for p in dmut.glob("resultados-*.csv"))
    for arq in suites:
        suite = arq.stem.replace("resultados-", "")
        linhas = ler_csv(arq)
        for r in linhas:
            if r["id"] in equiv:
                r["classe"] = "equivalente_confirmado"
        L += [f"## Suite {suite} ({len(linhas)} mutantes registrados)", ""]
        c = Counter(r["classe"] for r in linhas)
        L.append("Classes: " + ", ".join(f"{k}={c[k]}" for k in CLASSES if c[k]))
        L.append("")
        L += tabela("Total", [], linhas, "todos")
        mods = sorted({r["modulo"] for r in linhas})
        ops = [o for o in OPERADORES if any(r["operador"] == o for r in linhas)]
        L += tabela("Por modulo", mods, linhas, "modulo")
        L += tabela("Por operador", ops, linhas, "operador")
        det = [r for r in linhas if r["classe"] == "detectado"]
        so_n = so_o = ambos = 0
        for r in det:
            ids = [x for x in r["testes_falhos"].split(";") if x]
            n = any(i.startswith("test/novos/") for i in ids)
            o = any(not i.startswith("test/novos/") for i in ids)
            if n and o:
                ambos += 1
            elif n:
                so_n += 1
            else:
                so_o += 1
        L += ["Atribuicao dos detectados (pelos IDs de testes que falharam): "
              f"so testes de test/novos={so_n}; so demais testes={so_o}; ambos={ambos}", ""]
    if not suites:
        L.append("Nenhum resultados-*.csv encontrado.")
    (dmut / "resumo.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print(f"resumo.md escrito em {dmut}")
    return 0


# ----------------------------------------------------------------------------


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("gerar")
    g.add_argument("--ref", default=REF_PADRAO)
    g.add_argument("--saida", default=str(DIR_MUT))
    g.set_defaults(f=cmd_gerar)
    v = sub.add_parser("validar")
    v.add_argument("--ref", default=REF_PADRAO)
    v.add_argument("--dir", default=str(DIR_MUT))
    v.set_defaults(f=cmd_validar)
    e = sub.add_parser("executar")
    e.add_argument("--suite", required=True)
    e.add_argument("--seletor", required=True)
    e.add_argument("--saida", required=True)
    e.add_argument("--ref", default=REF_PADRAO)
    e.add_argument("--dir", default=str(DIR_MUT), help="pasta com mutantes.csv e diffs/")
    e.add_argument("--ids", default="", help="lista de IDs separados por virgula (smoke)")
    e.add_argument("--limite", type=int, default=0)
    e.set_defaults(f=cmd_executar)
    r = sub.add_parser("resumir")
    r.add_argument("--dir", default=str(DIR_MUT))
    r.set_defaults(f=cmd_resumir)
    a = ap.parse_args()
    os.chdir(RAIZ)
    return a.f(a)


if __name__ == "__main__":
    sys.exit(main())
