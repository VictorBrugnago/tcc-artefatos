"""Testes novos (N) da F2, lote L4: src/themes/loader.py (leitura somente leitura de src/themes)."""

import pytest

from src.themes.loader import (
    DEFAULT_COLORS,
    _normalize_theme,
    get_theme,
    list_themes,
    load_all_themes,
)

# Tabela de temas do README.md:153-157.
TEMAS_README = {
    "default", "light", "dark", "github_dimmed",
    "dracula", "nord", "gruvbox", "gruvbox_light", "one_dark", "monokai",
    "tokyo_night", "solarized_dark", "solarized_light",
    "catppuccin_latte", "catppuccin_frappe", "catppuccin_macchiato", "catppuccin_mocha",
    "palenight", "material_darker", "material_ocean", "ayu", "ayu_light", "ayu_mirage",
    "synthwave", "cyberpunk", "ocean", "forest", "sunset", "midnight", "aurora",
    "neon", "retro", "lavender", "rose_pine", "rose_pine_dawn",
}


@pytest.mark.contrato
def test_C439_colors_ausente_recebe_todos_os_default_colors():
    """C439 | contrato: src/themes/loader.py:65 (docstring 'all required color properties with defaults')."""
    resultado = _normalize_theme("qualquer", {})
    assert resultado["colors"] == DEFAULT_COLORS


@pytest.mark.contrato
def test_C439_colors_parcial_so_substitui_as_chaves_informadas():
    """C439 | contrato: src/themes/loader.py:65 (docstring 'all required color properties with defaults')."""
    resultado = _normalize_theme("qualquer", {"colors": {"bg_color": "#000000"}})
    assert resultado["colors"] == {**DEFAULT_COLORS, "bg_color": "#000000"}


@pytest.mark.caracterizacao
@pytest.mark.parametrize(
    "nome, dados, esperado",
    [
        ("tokyo_night", {}, "TokyoNight"),
        ("default", {}, ""),
        ("dark", {"suffix": ""}, ""),
        ("dark", {"suffix": "Custom"}, "Custom"),
    ],
)
def test_C441_suffix_derivado_do_nome_ou_mantido(nome, dados, esperado):
    """C441 | caracterizacao: src/themes/loader.py:72-76."""
    assert _normalize_theme(nome, dados)["suffix"] == esperado


@pytest.mark.contrato
def test_C447_load_all_themes_inclui_os_temas_do_readme_e_25_ou_mais():
    """C447 | contrato: README.md:151 ('25+ built-in themes') e tabela README.md:153-157."""
    temas = load_all_themes()
    assert TEMAS_README - set(temas) == set()
    assert len(temas) >= 25


@pytest.mark.contrato
def test_C448_get_theme_desconhecido_devolve_none():
    """C448 | contrato: src/themes/loader.py:97-98 (type hint Optional[Dict])."""
    assert get_theme("tema_que_nao_existe") is None


@pytest.mark.contrato
def test_C448_get_theme_conhecido_igual_ao_de_load_all_themes():
    """C448 | contrato: src/themes/loader.py:97-98 (get a specific theme by name)."""
    assert get_theme("dracula") == load_all_themes()["dracula"]


@pytest.mark.contrato
def test_C448_list_themes_lista_os_mesmos_nomes_de_load_all_themes():
    """C448 | contrato: src/themes/loader.py:103-105 (list all available theme names)."""
    assert list_themes() == list(load_all_themes().keys())
