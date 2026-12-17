"""Testes novos (N) da F2, lote L6: resolve_repo_filter (api/deps/token_scope.py)."""

import pytest

from api.deps.token_scope import resolve_repo_filter
from src.core.repository_filter import RepositoryFilter


@pytest.mark.contrato
def test_C473_token_do_usuario_deixa_repositorios_privados_visiveis():
    """C473 | contrato: api/deps/token_scope.py:9-12 (docstring 'private repositories are visible')."""
    filtro = resolve_repo_filter(user_owns_token=True)
    assert isinstance(filtro, RepositoryFilter)
    assert filtro.exclude_private_repos is False


@pytest.mark.caracterizacao
def test_C473_token_do_usuario_mantem_demais_flags_no_padrao():
    """C473 | caracterizacao: api/deps/token_scope.py:22-23 (devolve RepositoryFilter() sem argumentos)."""
    filtro = resolve_repo_filter(user_owns_token=True)
    assert vars(filtro) == vars(RepositoryFilter())
    assert (
        filtro.include_forked_repos,
        filtro.exclude_contrib_repos,
        filtro.exclude_archive_repos,
        filtro.exclude_public_repos,
        filtro.mask_private_repos,
    ) == (False, False, True, False, True)


@pytest.mark.contrato
def test_C474_token_do_servidor_exclui_repositorios_privados():
    """C474 | contrato: api/deps/token_scope.py:12-16 e CHANGELOG.md:16 ('always exclude private repos')."""
    filtro = resolve_repo_filter(user_owns_token=False)
    assert isinstance(filtro, RepositoryFilter)
    assert filtro.exclude_private_repos is True


@pytest.mark.caracterizacao
def test_C474_token_do_servidor_mantem_demais_flags_no_padrao():
    """C474 | caracterizacao: api/deps/token_scope.py:25 (RepositoryFilter(exclude_private_repos=True))."""
    filtro = resolve_repo_filter(user_owns_token=False)
    esperado = vars(RepositoryFilter())
    esperado["exclude_private_repos"] = True
    assert vars(filtro) == esperado
    assert (
        filtro.include_forked_repos,
        filtro.exclude_contrib_repos,
        filtro.exclude_archive_repos,
        filtro.exclude_public_repos,
        filtro.mask_private_repos,
    ) == (False, False, True, False, True)


@pytest.mark.contrato
def test_C475_restricao_vale_com_variavel_de_ambiente_definida(monkeypatch):
    """C475 | contrato: api/deps/token_scope.py:11-12 (docstring 'regardless of the EXCLUDE_PRIVATE_REPOS environment variable')."""
    monkeypatch.setenv("EXCLUDE_PRIVATE_REPOS", "false")
    assert resolve_repo_filter(user_owns_token=False).exclude_private_repos is True


@pytest.mark.caracterizacao
def test_C475_argumento_posicional_levanta_typeerror():
    """C475 | caracterizacao: api/deps/token_scope.py:6 (assinatura com '*': somente palavra-chave)."""
    with pytest.raises(TypeError, match="positional"):
        resolve_repo_filter(True)
