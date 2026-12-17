"""Testes novos (N, lote L1) de src/presentation/stats_formatter.py."""
import re

import pytest

from src.presentation.stats_formatter import StatsFormatter


@pytest.mark.contrato
@pytest.mark.parametrize("name, expected", [("Chris", "Chris'"), ("Alice", "Alice's"), ("James", "James'")])
def test_C391_format_name_sufixo_possessivo(name, expected):
    """C391: nome terminado em 's' recebe apenas apostrofo, senao 's. Fonte: stats_formatter.py:18-20 (docstring)."""
    assert StatsFormatter.format_name(name) == expected


@pytest.mark.contrato
@pytest.mark.parametrize("number, expected", [(0, "0"), (-1234, "-1,234"), (1234, "1,234"), (1234567, "1,234,567")])
def test_C395_format_number_separador_de_milhar(number, expected):
    """C395: separador de milhar, inclusive zero e negativo. Fonte: stats_formatter.py:28-31 (docstring '1,234')."""
    assert StatsFormatter.format_number(number) == expected


@pytest.mark.contrato
def test_C401_language_progress_acumula_x_e_usa_total_width():
    """C401: largura = prop% * total_width e o x do 2o segmento e a largura do 1o. Fonte: stats_formatter.py:41-45 (docstring)."""
    languages = {
        "Python": {"size": 60, "prop": 60, "color": "#111111"},
        "Go": {"size": 40, "prop": 40, "color": "#222222"},
    }
    svg = StatsFormatter.format_language_progress(languages, total_width=100)
    assert re.findall(r'<rect x="([\d.]+)" y="0" width="([\d.]+)"', svg) == [("0.00", "60.00"), ("60.00", "40.00")]


@pytest.mark.contrato
def test_C407_language_list_padrao_mostra_8_itens():
    """C407: max_items padrao 8; 9 linguagens mostram as 8 primeiras. Fonte: stats_formatter.py:63,68 (assinatura e docstring)."""
    languages = {f"L{i}": {"size": 10 - i, "prop": 5.0, "color": "#abcdef"} for i in range(1, 10)}
    html = StatsFormatter.format_language_list(languages, text_color="#111111")
    assert re.findall(r'color: #111111;">(\w+)</span>', html) == [f"L{i}" for i in range(1, 9)]


@pytest.mark.contrato
def test_C410_puzzle_blocks_dicionario_vazio_devolve_string_vazia():
    """C410: sem linguagens nao ha blocos. Fonte: stats_formatter.py:109,113-114 (retorno str)."""
    assert StatsFormatter.format_puzzle_blocks({}) == ""
