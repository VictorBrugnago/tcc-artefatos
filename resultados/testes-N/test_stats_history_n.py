"""Testes novos (N) da F2, lote L5: funcoes puras de StatsHistoryGenerator."""

import pytest

from src.generators.stats_history import StatsHistoryGenerator


def _gerador():
    # __init__ so guarda atributos; metodos puros nao usam colaboradores (P6).
    return StatsHistoryGenerator(config=None, stats=None, formatter=None, template_engine=None)


@pytest.mark.caracterizacao
@pytest.mark.parametrize("valor", [0, -5, 1, 5, 10])
def test_C366_valores_ate_dez_devolvem_dez(valor):
    """C366 | caracterizacao: src/generators/stats_history.py:331-334 (piso 10)."""
    assert StatsHistoryGenerator._nice_max(valor) == 10


@pytest.mark.caracterizacao
@pytest.mark.parametrize(
    "valor, esperado",
    [(11, 15), (15, 15), (16, 20), (20, 20), (21, 30), (31, 50), (51, 100), (100, 100), (101, 150)],
)
def test_C367_arredondamento_exato(valor, esperado):
    """C367 | caracterizacao: src/generators/stats_history.py:335-345 (degraus 1.5/2/3/5/10)."""
    assert StatsHistoryGenerator._nice_max(valor) == esperado


@pytest.mark.contrato
def test_C367_arredonda_para_cima_nunca_abaixo_do_valor():
    """C367 | contrato: src/generators/stats_history.py:323-325 (docstring 'Round up')."""
    valores = list(range(1, 2001)) + [12345, 99999, 1_000_000]
    abaixo = [v for v in valores if StatsHistoryGenerator._nice_max(v) < v]
    assert abaixo == []


@pytest.mark.contrato
@pytest.mark.parametrize("y_max", [1, 10, 12, 150])
def test_C369_ticks_vao_de_zero_ao_nice_max(y_max):
    """C369 | contrato: src/generators/stats_history.py:155-157 (docstring 'from 0 to the nice max')."""
    ticks = _gerador()._compute_y_ticks(y_max)
    assert (ticks[0], ticks[-1]) == (0, StatsHistoryGenerator._nice_max(y_max))


@pytest.mark.caracterizacao
@pytest.mark.parametrize(
    "y_max, esperado",
    [(1, [0, 2, 4, 6, 8, 10]), (10, [0, 2, 4, 6, 8, 10]), (12, [0, 3, 6, 9, 12, 15])],
)
def test_C369_passo_dos_ticks(y_max, esperado):
    """C369 | caracterizacao: src/generators/stats_history.py:158-159 (passo nice // 5)."""
    assert _gerador()._compute_y_ticks(y_max) == esperado


@pytest.mark.contrato
def test_C371_devolve_maior_valor_entre_as_series_ativas():
    """C371 | contrato: src/generators/stats_history.py:140-143 (docstring 'Maximum value found')."""
    historico = [
        {"total_stars": 3, "total_forks": 9},
        {"total_stars": 7, "total_forks": 2},
    ]
    assert _gerador()._compute_y_max(historico, ["total_stars", "total_forks"]) == 9


@pytest.mark.contrato
def test_C371_considera_so_as_series_informadas():
    """C371 | contrato: src/generators/stats_history.py:136-138 (docstring ':param series: Active series keys')."""
    historico = [{"total_stars": 3, "total_forks": 99}]
    assert _gerador()._compute_y_max(historico, ["total_stars"]) == 3


@pytest.mark.caracterizacao
def test_C371_none_conta_zero_e_piso_um():
    """C371 | caracterizacao: src/generators/stats_history.py:144-151 (None -> 0; max(.., 1))."""
    historico = [{"total_stars": None}, {"total_stars": 0}, {}]
    assert _gerador()._compute_y_max(historico, ["total_stars"]) == 1


@pytest.mark.caracterizacao
def test_C371_valores_negativos_sao_ignorados():
    """C371 | caracterizacao: src/generators/stats_history.py:148-150 (val > max_val)."""
    assert _gerador()._compute_y_max([{"total_stars": -4}, {"total_stars": 2}], ["total_stars"]) == 2


@pytest.mark.contrato
def test_C372_descarta_series_so_com_zero_ou_none_ou_ausentes():
    """C372 | contrato: src/generators/stats_history.py:121 (docstring 'at least one non-zero value')."""
    historico = [
        {"total_stars": 0, "total_forks": None},
        {"total_stars": 0, "total_forks": None, "total_issues": 4},
    ]
    assert _gerador()._filter_active_series(historico) == ["total_issues"]


@pytest.mark.caracterizacao
def test_C372_ordem_segue_a_lista_de_series():
    """C372 | caracterizacao: src/generators/stats_history.py:123-128 (iteracao sobre _SERIES)."""
    historico = [{"total_issues": 1, "total_stars": 2, "total_forks": 3}]
    assert _gerador()._filter_active_series(historico) == ["total_stars", "total_forks", "total_issues"]


@pytest.mark.contrato
def test_C374_milhar_formatado_com_k():
    """C374 | contrato: src/generators/stats_history.py:350 (docstring exemplo '1.2k')."""
    assert StatsHistoryGenerator._format_tick(1200) == "1.2k"


@pytest.mark.caracterizacao
@pytest.mark.parametrize(
    "valor, esperado",
    [(0, "0"), (999, "999"), (1000, "1.0k"), (1500, "1.5k"), (1_000_000, "1.0M")],
)
def test_C374_limites_de_formatacao(valor, esperado):
    """C374 | caracterizacao: src/generators/stats_history.py:353-358 (limiares 1000 e 1_000_000)."""
    assert StatsHistoryGenerator._format_tick(valor) == esperado
