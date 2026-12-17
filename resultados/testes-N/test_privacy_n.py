"""Testes novos (N, lote L2) de src/utils/privacy.py."""
import pytest

from src.utils.privacy import (
    mask_detailed_repo,
    mask_repo_names,
    mask_weekly_commits,
    should_mask_private,
)


@pytest.mark.contrato
def test_C009_should_mask_private_none_e_falso():
    """C009: None nao e valor verdadeiro. Fonte: privacy.py:9,12-13 (docstring 'truthy values')."""
    assert should_mask_private(None) is False


@pytest.mark.caracterizacao
@pytest.mark.parametrize("flag", ["1", "yes", "on", "true", " TRUE ", "Yes"])
def test_C010_should_mask_private_textos_verdadeiros(flag):
    """C010: textos verdadeiros de env/config (case-insensitive, com strip). Fonte: privacy.py:9,14 (docstring + conjunto)."""
    assert should_mask_private(flag) is True


@pytest.mark.contrato
@pytest.mark.parametrize("flag", ["0", "no", "off", "", "maybe"])
def test_C011_should_mask_private_textos_nao_verdadeiros(flag):
    """C011: textos fora do conjunto verdadeiro devolvem False. Fonte: privacy.py:9,14."""
    assert should_mask_private(flag) is False


@pytest.mark.contrato
def test_C015_mask_repo_names_mascara_so_privados_e_mantem_ordem():
    """C015: repo privado vira nome canonico mascarado; publico fica igual; ordem preservada. Fonte: privacy.py:23-37 (docstring)."""
    visibility = {"pub-a": False, "secret": True, "pub-b": False}
    result = mask_repo_names(["pub-a", "secret", "pub-b"], visibility, "alice", mask_enabled=True)
    assert result == ["pub-a", "alice/private-repo", "pub-b"]


@pytest.mark.contrato
def test_C021_mask_weekly_commits_desabilitado_nao_mascara():
    """C021: com mask_enabled=False os itens saem sem mascaramento. Fonte: privacy.py:46-48 (docstring)."""
    commits = [{"repo": "secret", "sha": "abc123", "description": "fix", "is_private": True}]
    result = mask_weekly_commits(commits, "alice", mask_enabled=False)
    assert result == [{"repo": "secret", "sha": "abc123", "description": "fix", "is_private": True}]


@pytest.mark.caracterizacao
def test_C022_mask_weekly_commits_mascara_repo_sha_e_descricao_dos_privados():
    """C022: commit privado tem repo, sha e description mascarados; publico intacto. Fonte: privacy.py:46,50-59 (docstring)."""
    commits = [
        {"repo": "secret", "sha": "abc123", "description": "fix token", "is_private": True},
        {"repo": "open", "sha": "def456", "description": "docs", "is_private": False},
    ]
    result = mask_weekly_commits(commits, "alice", mask_enabled=True)
    assert result == [
        {"repo": "alice/private-repo", "sha": "private", "description": "Private commit", "is_private": True},
        {"repo": "open", "sha": "def456", "description": "docs", "is_private": False},
    ]


@pytest.mark.caracterizacao
def test_C028_mask_detailed_repo_privado_oculta_campos_sensiveis():
    """C028: repo privado perde nome, descricao, url, homepage, linguagens e topicos. Fonte: privacy.py:63,67-77 (docstring + nome canonico)."""
    repo = {
        "name": "secret",
        "full_name": "alice/secret",
        "is_private": True,
        "description": "top secret",
        "html_url": "https://github.com/alice/secret",
        "homepage": "https://secret.example",
        "language": "Python",
        "languages": {"Python": 100},
        "topics": ["internal"],
        "stars": 7,
    }
    result = mask_detailed_repo(repo, "alice", mask_enabled=True)
    assert result == {
        "name": "private-repo",
        "full_name": "alice/private-repo",
        "is_private": True,
        "description": "",
        "html_url": None,
        "homepage": "",
        "language": None,
        "languages": {},
        "topics": [],
        "stars": 7,
    }
