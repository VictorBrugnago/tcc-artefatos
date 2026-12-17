"""Testes novos (N) da F2, lote L5: funcoes puras de CommitCalendarGenerator."""

from datetime import datetime, timezone

import pytest

from src.generators.commit_calendar import CommitCalendarGenerator


def _gerador():
    # __init__ so guarda atributos; metodos puros nao usam colaboradores (P6).
    return CommitCalendarGenerator(config=None, stats=None, formatter=None, template_engine=None)


def _commits(**contagens):
    return [{"repo": nome} for nome, n in contagens.items() for _ in range(n)]


@pytest.mark.contrato
def test_C346_repositorio_com_mais_commits_vem_primeiro():
    """C346 | contrato: src/generators/commit_calendar.py:102 (docstring 'by commit frequency')."""
    assert _gerador()._ordered_repositories(_commits(a=1, b=3, c=2)) == ["b", "c", "a"]


@pytest.mark.caracterizacao
def test_C346_empate_desempatado_por_nome_ascendente():
    """C346 | caracterizacao: src/generators/commit_calendar.py:109 (chave (-contagem, nome))."""
    assert _gerador()._ordered_repositories(_commits(zeta=2, alfa=2, meio=2)) == ["alfa", "meio", "zeta"]


@pytest.mark.caracterizacao
def test_C346_limita_a_dez_repositorios():
    """C346 | caracterizacao: src/generators/commit_calendar.py:110 (fatia [:10])."""
    commits = [{"repo": f"r{i:02d}"} for i in range(12)]
    assert _gerador()._ordered_repositories(commits) == [f"r{i:02d}" for i in range(10)]


@pytest.mark.caracterizacao
@pytest.mark.parametrize("repos, esperado", [(0, 384), (4, 384), (5, 402)])
def test_C360_altura_acompanha_linhas_da_legenda(repos, esperado):
    """C360 | caracterizacao: src/generators/commit_calendar.py:260-264 (348 + linhas*18 + 18)."""
    assert _gerador()._compute_svg_height(repos) == esperado


@pytest.mark.contrato
def test_C361_nome_iana_valido_resolve_para_zoneinfo_com_a_chave():
    """C361 | contrato: src/generators/commit_calendar.py:272-275 (docstring 'IANA timezone name')."""
    assert CommitCalendarGenerator._resolve_timezone("America/Sao_Paulo").key == "America/Sao_Paulo"


@pytest.mark.caracterizacao
def test_C361_nome_invalido_cai_para_utc():
    """C361 | caracterizacao: src/generators/commit_calendar.py:276-279 (fallback UTC)."""
    assert CommitCalendarGenerator._resolve_timezone("Nao/Existe").key == "UTC"


@pytest.mark.contrato
def test_C362_iso_valido_devolve_datetime():
    """C362 | contrato: src/generators/commit_calendar.py:284-288 (docstring 'Parsed datetime')."""
    resultado = CommitCalendarGenerator._parse_timestamp("2026-03-04T05:06:07+00:00")
    assert resultado == datetime(2026, 3, 4, 5, 6, 7, tzinfo=timezone.utc)


@pytest.mark.caracterizacao
def test_C362_sufixo_z_vira_utc():
    """C362 | caracterizacao: src/generators/commit_calendar.py:293 (replace Z -> +00:00)."""
    resultado = CommitCalendarGenerator._parse_timestamp("2026-03-04T05:06:07Z")
    assert resultado == datetime(2026, 3, 4, 5, 6, 7, tzinfo=timezone.utc)


@pytest.mark.caracterizacao
@pytest.mark.parametrize("valor", [None, 20260304, "nao-e-data"])
def test_C362_nao_str_ou_iso_invalido_devolve_none(valor):
    """C362 | caracterizacao: src/generators/commit_calendar.py:289-295 (docstring 'or None')."""
    assert CommitCalendarGenerator._parse_timestamp(valor) is None


@pytest.mark.contrato
@pytest.mark.parametrize(
    "bruto, esperado",
    [
        ("&", "&amp;"),
        ("<", "&lt;"),
        (">", "&gt;"),
        ('"', "&quot;"),
        ("'", "&apos;"),
    ],
)
def test_C363_escapa_cada_entidade_xml(bruto, esperado):
    """C363 | contrato: src/generators/commit_calendar.py:299-310 (docstring 'Escape basic XML entities')."""
    assert CommitCalendarGenerator._escape_xml(bruto) == esperado


@pytest.mark.contrato
def test_C363_ecomercial_nao_e_escapado_duas_vezes():
    """C363 | contrato: src/generators/commit_calendar.py:299-310 (entidades geradas permanecem validas)."""
    assert CommitCalendarGenerator._escape_xml("<a & b>") == "&lt;a &amp; b&gt;"


@pytest.mark.contrato
@pytest.mark.parametrize("bruto", [[60, 85], ["60", "85"]])
def test_C364_intervalo_vira_dois_inteiros(bruto):
    """C364 | contrato: src/generators/commit_calendar.py:315-321 (docstring 'Two-item integer range')."""
    assert CommitCalendarGenerator._parse_range(bruto) == [60, 85]


@pytest.mark.caracterizacao
def test_C364_lista_curta_levanta_index_error():
    """C364 | caracterizacao: src/generators/commit_calendar.py:321 (value[1] fora do alcance)."""
    with pytest.raises(IndexError):
        CommitCalendarGenerator._parse_range([60])
