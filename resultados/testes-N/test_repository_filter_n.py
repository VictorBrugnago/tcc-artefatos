"""Testes novos (N) da F2, lote L3: RepositoryFilter."""

import pytest

from src.core.repository_filter import RepositoryFilter

FLAGS_PADRAO = {
    "include_forked_repos": False,
    "exclude_contrib_repos": False,
    "exclude_archive_repos": True,
    "exclude_private_repos": False,
    "exclude_public_repos": False,
    "mask_private_repos": True,
}


@pytest.mark.contrato
def test_C048_valores_padrao_sem_kwargs():
    """C048 | contrato: config.yml:25-30 e README.md:539-542 (valores padrao das flags)."""
    f = RepositoryFilter()
    assert {nome: getattr(f, nome) for nome in FLAGS_PADRAO} == FLAGS_PADRAO


@pytest.mark.contrato
def test_C049_exclude_repos_lista_separada_por_virgula():
    """C049 | contrato: README.md:537 (excluded_repos "repo1,repo2")."""
    assert RepositoryFilter(exclude_repos="repo1,repo2").exclude_repos == {"repo1", "repo2"}


@pytest.mark.contrato
@pytest.mark.parametrize("kwargs", [{}, {"exclude_repos": None}, {"exclude_repos": ""}])
def test_C053_exclude_repos_ausente_ou_vazio_vira_conjunto_vazio(kwargs):
    """C053 | contrato: repository_filter.py:22 (type hint Set[str]) e config.yml:23 (excluded_repos "")."""
    assert RepositoryFilter(**kwargs).exclude_repos == set()


@pytest.mark.contrato
def test_C055_exclude_langs_lista_separada_por_virgula():
    """C055 | contrato: README.md:538 (excluded_langs "HTML,CSS")."""
    assert RepositoryFilter(exclude_langs="HTML,CSS").exclude_langs == {"HTML", "CSS"}


@pytest.mark.contrato
def test_C056_manually_added_repos_formato_owner_repo():
    """C056 | contrato: config.yml:34 (Format: owner/repo,owner/repo)."""
    f = RepositoryFilter(manually_added_repos="owner/repo1,owner/repo2")
    assert f.manually_added_repos == {"owner/repo1", "owner/repo2"}


@pytest.mark.contrato
@pytest.mark.parametrize("kwargs", [{}, {"manually_added_repos": ""}])
def test_C056_manually_added_repos_vazio_vira_conjunto_vazio(kwargs):
    """C056 | contrato: config.yml:34 (valor padrao "") e repository_filter.py:41 (type hint Set[str])."""
    assert RepositoryFilter(**kwargs).manually_added_repos == set()


@pytest.mark.contrato
@pytest.mark.parametrize("kwargs", [{}, {"only_included_repos": None}, {"only_included_repos": ""}])
def test_C057_only_included_repos_vazio_sem_restricao(kwargs):
    """C057 | contrato: config.yml:35 (If set, only these repos are included; padrao "")."""
    assert RepositoryFilter(**kwargs).only_included_repos == set()


@pytest.mark.contrato
@pytest.mark.parametrize("flag,padrao", sorted(FLAGS_PADRAO.items()))
def test_C059_flag_booleana_true_false_e_none(flag, padrao):
    """C059 | contrato: README.md:539-542, config.yml:25-30 (textos true/false) e helpers.py:8 (fallback ao default)."""
    assert getattr(RepositoryFilter(**{flag: "true"}), flag) is True
    assert getattr(RepositoryFilter(**{flag: "false"}), flag) is False
    assert getattr(RepositoryFilter(**{flag: None}), flag) is padrao
