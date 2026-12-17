"""Configuracao dos testes novos (N) da F2: registra os marcadores de fonte da expectativa."""


def pytest_configure(config):
    config.addinivalue_line("markers", "contrato: expectativa tirada de docstring, README, CHANGELOG, type hint ou modelo")
    config.addinivalue_line("markers", "decisao: expectativa decidida pelo pesquisador")
    config.addinivalue_line("markers", "caracterizacao: expectativa tirada apenas do comportamento atual do codigo")
