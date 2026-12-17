"""Testes novos (N, lote L1) de src/presentation/visual_algorithms.py."""
import re

import pytest

from src.presentation.visual_algorithms import generate_palette_colors, treemap_slice_dice

FLAT_SAT = [100, 100]
FLAT_LIGHT = [50, 50]


@pytest.mark.contrato
@pytest.mark.parametrize("count", [0, -3])
def test_C419_count_nao_positivo_devolve_lista_vazia(count):
    """C419: count 0 ou negativo gera zero cores. Fonte: src/presentation/visual_algorithms.py:17,22 (docstring)."""
    assert generate_palette_colors(count, 0, FLAT_SAT, FLAT_LIGHT, 0) == []


@pytest.mark.contrato
def test_C419_count_um_devolve_uma_cor():
    """C419: count 1 gera uma cor; hue 0, S=100%, L=50% e vermelho puro. Fonte: visual_algorithms.py:17-22 (docstring)."""
    assert generate_palette_colors(1, 0, FLAT_SAT, FLAT_LIGHT, 0) == ["#ff0000"]


@pytest.mark.contrato
def test_C420_cores_hex_minusculas_e_tamanho_igual_a_count():
    """C420: count cores, todas no formato #rrggbb minusculo. Fonte: visual_algorithms.py:22 (docstring 'hex color strings')."""
    colors = generate_palette_colors(5, 210, [40, 80], [40, 70], 60)
    assert len(colors) == 5
    assert [bool(re.fullmatch(r"#[0-9a-f]{6}", c)) for c in colors] == [True] * 5


@pytest.mark.contrato
@pytest.mark.parametrize("hue, expected", [(0, "#ff0000"), (360, "#ff0000"), (120, "#00ff00"), (240, "#0000ff")])
def test_C423_hue_spread_zero_mantem_matiz_fixo(hue, expected):
    """C423: com hue_spread=0 todas as cores tem o matiz base (360 = 0). Fonte: visual_algorithms.py:18,21 (docstring)."""
    assert generate_palette_colors(4, hue, FLAT_SAT, FLAT_LIGHT, 0) == [expected] * 4


@pytest.mark.contrato
@pytest.mark.parametrize(
    "values, width, height",
    [([], 100, 50), ([1, 2], 0, 50), ([1, 2], 100, 0), ([0, 0], 100, 50)],
    ids=["values_vazio", "largura_zero", "altura_zero", "soma_zero"],
)
def test_C426_entrada_sem_area_ou_sem_valores_devolve_lista_vazia(values, width, height):
    """C426: nada a dividir devolve []. Fonte: visual_algorithms.py:67-72 (retorno lista de retangulos)."""
    assert treemap_slice_dice(values, 0, 0, width, height) == []


@pytest.mark.contrato
def test_C427_um_valor_ocupa_a_area_toda():
    """C427: um valor devolve um retangulo com a area inteira. Fonte: visual_algorithms.py:57-65,77-78 (docstring)."""
    assert treemap_slice_dice([5], 10, 20, 100, 50) == [(10, 20, 100, 50)]


@pytest.mark.contrato
def test_C427_dois_valores_dividem_a_largura_pela_razao():
    """C427: dois valores [1,3] dividem a largura 25%/75% (vertical=True). Fonte: visual_algorithms.py:57-65,80-85 (docstring)."""
    assert treemap_slice_dice([1, 3], 10, 20, 100, 50) == [(10, 20, 25.0, 50), (35.0, 20, 75.0, 50)]


@pytest.mark.contrato
def test_C428_vertical_false_divide_a_altura():
    """C428: vertical=False divide a altura (25%/75%) e mantem a largura. Fonte: visual_algorithms.py:64,86-90 (docstring 'vertical')."""
    assert treemap_slice_dice([1, 3], 10, 20, 100, 50, vertical=False) == [
        (10, 20, 100, 12.5),
        (10, 32.5, 100, 37.5),
    ]


@pytest.mark.contrato
@pytest.mark.parametrize("n", [3, 4, 6])
def test_C429_tres_ou_mais_valores_cobrem_a_area_proporcionalmente(n):
    """C429: n retangulos, area total = largura*altura, area proporcional ao valor. Fonte: visual_algorithms.py:57-61 (docstring)."""
    values = list(range(1, n + 1))
    rects = treemap_slice_dice(values, 0, 0, 120, 60)
    areas = [w * h for _, _, w, h in rects]
    expected = [v / sum(values) * 120 * 60 for v in values]
    assert (len(rects), sum(areas)) == (n, pytest.approx(7200))
    assert areas == pytest.approx(expected)
