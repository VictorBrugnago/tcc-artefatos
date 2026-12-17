"""Testes novos (N) da F2, lote L3: DisplaySettings."""

import pytest

from src.core.display_settings import DisplaySettings

FLAGS = [
    "show_total_contributions",
    "show_repositories",
    "show_lines_changed",
    "show_avg_percent",
    "show_collaborators",
    "show_contributors",
    "show_views",
    "show_clones",
    "show_forks",
    "show_stars",
    "show_pull_requests",
    "show_issues",
]


def _estado(settings):
    return {nome: getattr(settings, nome) for nome in FLAGS}


@pytest.mark.contrato
def test_C061_sem_kwargs_os_12_flags_sao_true():
    """C061 | contrato: config.yml:38-49 (todos "true") e README.md:549."""
    assert _estado(DisplaySettings()) == {nome: True for nome in FLAGS}


@pytest.mark.contrato
@pytest.mark.parametrize("flag", FLAGS)
def test_C062_flag_false_esconde_somente_ela(flag):
    """C062 | contrato: config.yml:37 (Set to "false" to hide specific stats)."""
    esperado = {nome: True for nome in FLAGS}
    esperado[flag] = False
    assert _estado(DisplaySettings(**{flag: "false"})) == esperado


@pytest.mark.contrato
@pytest.mark.parametrize("flag", FLAGS)
def test_C064_flag_none_cai_no_default_true(flag):
    """C064 | contrato: helpers.py:8 (to_bool: default fallback) e config.yml:38-49 (padrao "true")."""
    assert getattr(DisplaySettings(**{flag: None}), flag) is True
