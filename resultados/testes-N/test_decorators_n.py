"""Testes novos (N, lote L2) de src/utils/decorators.py."""
from types import SimpleNamespace

import pytest

from src.utils.decorators import _resolve_dotted_attr, lazy_async_property


@pytest.mark.contrato
@pytest.mark.parametrize(
    "path, expected",
    [("name", "root"), ("_repo_stats.name", "repo-x"), ("_repo_stats.owner.login", "alice")],
)
def test_C031_resolve_dotted_attr_resolve_um_ou_varios_segmentos(path, expected):
    """C031: caminho pontilhado resolve o atributo (1, 2 e 3 segmentos). Fonte: decorators.py:10-15 (docstring)."""
    obj = SimpleNamespace(name="root", _repo_stats=SimpleNamespace(name="repo-x", owner=SimpleNamespace(login="alice")))
    assert _resolve_dotted_attr(obj, path) == expected


@pytest.mark.contrato
@pytest.mark.parametrize("path", ["ausente", "_repo_stats.ausente", "vazio.name", "_repo_stats.name.ausente"])
def test_C032_resolve_dotted_attr_segmento_ausente_ou_none_devolve_none(path):
    """C032: segmento inexistente ou intermediario None devolve None. Fonte: decorators.py:14 (docstring)."""
    obj = SimpleNamespace(vazio=None, _repo_stats=SimpleNamespace(name="repo-x"))
    # "_repo_stats.name.ausente": getattr("repo-x", "ausente", None) -> None
    assert _resolve_dotted_attr(obj, path) is None


class _Holder:
    """Objeto de apoio com cache simples e um loader que conta chamadas."""

    def __init__(self, cache=None, loaded=None):
        self._cache = cache
        self._loaded = loaded
        self.load_calls = 0

    async def load(self):
        self.load_calls += 1
        self._cache = self._loaded

    @lazy_async_property("_cache", "load")
    async def get_value(self):
        return "padrao"


@pytest.mark.contrato
async def test_C034_lazy_async_property_cache_preenchido_nao_chama_loader():
    """C034: valor ja em cache e devolvido sem chamar o loader. Fonte: decorators.py:25-28 (docstring)."""
    holder = _Holder(cache=42, loaded=99)
    assert await holder.get_value() == 42
    assert holder.load_calls == 0


@pytest.mark.contrato
async def test_C035_lazy_async_property_cache_none_chama_loader_uma_vez():
    """C035: cache None -> loader chamado uma vez e valor carregado devolvido. Fonte: decorators.py:25-28 (docstring)."""
    holder = _Holder(cache=None, loaded=99)
    assert await holder.get_value() == 99
    assert holder.load_calls == 1


@pytest.mark.contrato
async def test_C036_lazy_async_property_cache_continua_none_devolve_corpo_padrao():
    """C036: se o cache segue None apos o loader, vale o retorno do corpo. Fonte: decorators.py:30-31 (docstring)."""
    holder = _Holder(cache=None, loaded=None)
    assert await holder.get_value() == "padrao"
    assert holder.load_calls == 1
