"""Testes novos (N) da F2, lote L6: modelos e validacao de api/models/requests.py.

Chamam o validador e os modelos pydantic direto (P8). Entradas com quebra de linha final e os
defaults de RepoQueryParams ficam de fora: suspeitas registradas em achados/L6-C488 e
achados/L6-C493 (P5).
"""

import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from api.models.requests import (
    GITHUB_USERNAME_PATTERN,
    PaginationParams,
    RepoQueryParams,
    validated_username,
)


def _erro(modelo, **campos):
    """Devolve (loc, tipo) do unico erro de validacao esperado."""
    with pytest.raises(ValidationError) as info:
        modelo(**campos)
    erros = info.value.errors()
    assert len(erros) == 1
    return erros[0]["loc"], erros[0]["type"]


@pytest.mark.caracterizacao
@pytest.mark.parametrize("nome", ["a", "octocat", "a-b", "12345", "a" * 39])
def test_C487_usernames_validos_sao_aceitos(nome):
    """C487 | caracterizacao: api/models/requests.py:9-11 (a docstring :17 cita 'GitHub's naming rules' sem enumerar)."""
    assert GITHUB_USERNAME_PATTERN.match(nome) is not None


@pytest.mark.caracterizacao
def test_C487_username_de_40_caracteres_e_rejeitado():
    """C487 | caracterizacao: api/models/requests.py:10 (limite {0,38} depois do primeiro caractere)."""
    assert GITHUB_USERNAME_PATTERN.match("a" * 40) is None


@pytest.mark.caracterizacao
@pytest.mark.parametrize(
    "nome",
    ["-a", "a-", "a--b", "a_b", ""],
    ids=["hifen_inicial", "hifen_final", "hifens_seguidos", "underscore", "vazio"],
)
def test_C488_usernames_fora_das_regras_sao_rejeitados(nome):
    """C488 | caracterizacao: api/models/requests.py:9-11 (regex); fonte :17 e README.md:698 sem enumerar as regras."""
    assert GITHUB_USERNAME_PATTERN.match(nome) is None


@pytest.mark.contrato
def test_C490_username_valido_e_devolvido():
    """C490 | contrato: api/models/requests.py:20-22 (docstring ':returns: The validated username')."""
    assert validated_username("octocat") == "octocat"


@pytest.mark.contrato
def test_C490_username_invalido_levanta_http_422():
    """C490 | contrato: api/models/requests.py:20-22 (docstring ':raises HTTPException: 422')."""
    with pytest.raises(HTTPException) as info:
        validated_username("-invalido")
    assert info.value.status_code == 422


@pytest.mark.caracterizacao
def test_C490_username_invalido_traz_o_texto_do_detalhe():
    """C490 | caracterizacao: api/models/requests.py:27-29 (detail 'Invalid GitHub username format')."""
    with pytest.raises(HTTPException) as info:
        validated_username("a--b")
    assert info.value.detail == "Invalid GitHub username format"


@pytest.mark.contrato
def test_C491_paginacao_tem_padroes_page_1_e_per_page_30():
    """C491 | contrato: README.md:663-664 (page 1, per_page 30)."""
    params = PaginationParams()
    assert (params.page, params.per_page) == (1, 30)


@pytest.mark.contrato
def test_C491_per_page_100_e_aceito():
    """C491 | contrato: README.md:664 (per_page max 100)."""
    assert PaginationParams(per_page=100).per_page == 100


@pytest.mark.contrato
def test_C491_per_page_101_e_rejeitado_pelo_maximo():
    """C491 | contrato: README.md:664 (per_page max 100)."""
    assert _erro(PaginationParams, per_page=101) == (("per_page",), "less_than_equal")


@pytest.mark.caracterizacao
def test_C491_page_zero_e_rejeitado():
    """C491 | caracterizacao: api/models/requests.py:35 (ge=1; o README nao fixa o minimo)."""
    assert _erro(PaginationParams, page=0) == (("page",), "greater_than_equal")


@pytest.mark.caracterizacao
def test_C491_per_page_zero_e_rejeitado():
    """C491 | caracterizacao: api/models/requests.py:36 (ge=1; o README nao fixa o minimo)."""
    assert _erro(PaginationParams, per_page=0) == (("per_page",), "greater_than_equal")


@pytest.mark.contrato
@pytest.mark.parametrize("limite", [1, 500])
def test_C493_limit_nos_extremos_de_1_a_500_e_aceito(limite):
    """C493 | contrato: README.md:667 ('Max repositories to return (1-500)')."""
    assert RepoQueryParams(limit=limite).limit == limite


@pytest.mark.contrato
@pytest.mark.parametrize(
    ("limite", "tipo"),
    [(0, "greater_than_equal"), (501, "less_than_equal")],
)
def test_C493_limit_fora_de_1_a_500_e_rejeitado(limite, tipo):
    """C493 | contrato: README.md:667 (limite 1-500)."""
    assert _erro(RepoQueryParams, limit=limite) == (("limit",), tipo)


@pytest.mark.contrato
@pytest.mark.parametrize("visibilidade", ["public", "private", "all"])
def test_C493_visibility_aceita_os_tres_valores_do_readme(visibilidade):
    """C493 | contrato: README.md:665 (`public`, `private`, or `all`)."""
    assert RepoQueryParams(visibility=visibilidade).visibility == visibilidade


@pytest.mark.contrato
@pytest.mark.parametrize("ordem", ["stars", "forks", "updated", "name"])
def test_C493_sort_aceita_os_quatro_valores_do_readme(ordem):
    """C493 | contrato: README.md:666 (`stars`, `forks`, `updated`, or `name`)."""
    assert RepoQueryParams(sort=ordem).sort == ordem


@pytest.mark.contrato
def test_C493_visibility_fora_do_conjunto_e_rejeitada():
    """C493 | contrato: README.md:665 (so public, private ou all)."""
    assert _erro(RepoQueryParams, visibility="internal") == (("visibility",), "literal_error")


@pytest.mark.contrato
def test_C493_sort_fora_do_conjunto_e_rejeitado():
    """C493 | contrato: README.md:666 (so stars, forks, updated ou name)."""
    assert _erro(RepoQueryParams, sort="size") == (("sort",), "literal_error")
