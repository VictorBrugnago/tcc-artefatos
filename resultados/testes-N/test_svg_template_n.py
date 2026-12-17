"""Testes novos (N) da F2, lote L4: SVGTemplate._apply_replacements."""

import pytest

from src.presentation.svg_template import SVGTemplate


def _template():
    # fs fake: _apply_replacements nao faz I/O (P6).
    return SVGTemplate("templates/", "out", fs=object())


@pytest.mark.contrato
def test_C431_placeholder_com_espacos_substituido_em_todas_as_ocorrencias():
    """C431 | contrato: src/presentation/svg_template.py:48 (formato '{{ placeholder }}')."""
    resultado = _template()._apply_replacements("{{ name }}-{{ name }}", {"name": "X"})
    assert resultado == "X-X"


@pytest.mark.contrato
def test_C431_placeholder_sem_espacos_nao_e_substituido():
    """C431 | contrato: src/presentation/svg_template.py:48 (formato '{{ placeholder }}')."""
    resultado = _template()._apply_replacements("{{name}} {{ name }}", {"name": "X"})
    assert resultado == "{{name}} X"


@pytest.mark.caracterizacao
@pytest.mark.parametrize(
    "valor, esperado",
    [(5, "5"), (1.5, "1.5"), (True, "True"), (None, "None")],
)
def test_C434_valores_nao_str_viram_str(valor, esperado):
    """C434 | caracterizacao: src/presentation/svg_template.py:55 (str(value))."""
    assert _template()._apply_replacements("<{{ v }}>", {"v": valor}) == f"<{esperado}>"


@pytest.mark.caracterizacao
def test_C434_placeholder_ausente_nos_replacements_fica_intacto():
    """C434 | caracterizacao: src/presentation/svg_template.py:54-55."""
    resultado = _template()._apply_replacements("{{ a }} {{ b }}", {"a": "1"})
    assert resultado == "1 {{ b }}"
