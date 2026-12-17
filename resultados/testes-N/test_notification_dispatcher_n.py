"""Testes novos (N) da F2, lote L6: _check_threshold e evaluate_conditions (notification_dispatcher).

So funcoes puras (P6/P8): nenhum envio de webhook e `dispatch_webhooks` nao e exercitado.
`contributions_record` nao e exercitado: a regra tem suspeita registrada em achados/L6-C563 (P5).
"""

import pytest

from api.services.notification_dispatcher import _check_threshold, evaluate_conditions


def _estrelas(valor):
    return {"total_stars": valor}


def _streak(valor):
    return {"current_streak": valor}


@pytest.mark.contrato
def test_C552_cruzar_o_limite_para_cima_dispara():
    """C552 | contrato: api/services/notification_dispatcher.py:21 (docstring 'crossed upward') e README.md:632."""
    assert _check_threshold("total_stars", 100, _estrelas(150), _estrelas(50)) is True


@pytest.mark.caracterizacao
def test_C552_valor_atual_igual_ao_limite_dispara():
    """C552 | caracterizacao: api/services/notification_dispatcher.py:26 (prev < limite <= cur)."""
    assert _check_threshold("total_stars", 100, _estrelas(100), _estrelas(99)) is True


@pytest.mark.contrato
@pytest.mark.parametrize(
    ("atual", "anterior"),
    [(200, 150), (50, 150), (80, 50)],
    ids=["ja_acima_do_limite", "queda", "abaixo_do_limite"],
)
def test_C553_sem_cruzamento_para_cima_nao_dispara(atual, anterior):
    """C553 | contrato: api/services/notification_dispatcher.py:21 e README.md:632 ('crosses the threshold upward')."""
    assert _check_threshold("total_stars", 100, _estrelas(atual), _estrelas(anterior)) is False


@pytest.mark.caracterizacao
def test_C553_valor_anterior_igual_ao_limite_nao_dispara():
    """C553 | caracterizacao: api/services/notification_dispatcher.py:26 (prev < limite exige prev estritamente abaixo)."""
    assert _check_threshold("total_stars", 100, _estrelas(150), _estrelas(100)) is False


@pytest.mark.caracterizacao
def test_C556_limite_de_estrelas_cruzado_gera_evento_com_texto():
    """C556 | caracterizacao: api/services/notification_dispatcher.py:51-53 (texto 'Stars crossed <limite>')."""
    eventos = evaluate_conditions({"stars_threshold": 500}, _estrelas(520), _estrelas(480))
    assert eventos == ["Stars crossed 500"]


@pytest.mark.caracterizacao
def test_C556_limite_em_texto_e_convertido_para_inteiro():
    """C556 | caracterizacao: api/services/notification_dispatcher.py:52 (int(stars_threshold))."""
    eventos = evaluate_conditions({"stars_threshold": "500"}, _estrelas(500), _estrelas(499))
    assert eventos == ["Stars crossed 500"]


@pytest.mark.contrato
def test_C559_streak_zerada_apos_positiva_gera_um_evento():
    """C559 | contrato: README.md:633 ('current_streak drops from > 0 to 0') e notification_dispatcher.py:39."""
    eventos = evaluate_conditions({"streak_broken": True}, _streak(0), _streak(7))
    assert len(eventos) == 1


@pytest.mark.contrato
@pytest.mark.parametrize(
    ("atual", "anterior"),
    [(0, 0), (5, 0), (3, 7), (7, 7)],
    ids=["ja_zerada", "retomada", "queda_parcial", "sem_mudanca"],
)
def test_C559_streak_que_nao_cai_para_zero_nao_gera_evento(atual, anterior):
    """C559 | contrato: README.md:633 (so dispara quando a streak cai de > 0 para 0)."""
    assert evaluate_conditions({"streak_broken": True}, _streak(atual), _streak(anterior)) == []


@pytest.mark.caracterizacao
def test_C559_texto_do_evento_de_streak_quebrada():
    """C559 | caracterizacao: api/services/notification_dispatcher.py:58-60 (texto 'Streak broken')."""
    assert evaluate_conditions({"streak_broken": True}, _streak(0), _streak(7)) == ["Streak broken"]
