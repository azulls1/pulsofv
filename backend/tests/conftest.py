"""Las pruebas no usan base de datos ni Redis: el contenido sale de fuente/contenido.json (lo genera
scripts/generar_semilla.py), las consultas se sustituyen en memoria (scripts/memoria_local.py) y los entregables se
leen de dev/entregables (los arma scripts/preparar_entregables.py)."""
import json
import sys
from datetime import date
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "backend"))
sys.path.insert(0, str(DEV / "fuente"))
sys.path.insert(0, str(DEV / "scripts"))

HOY = date(2026, 12, 6)  # fecha fija: las pruebas de plazo no dependen del reloj


@pytest.fixture
def contenido():
    return json.loads((DEV / "fuente" / "contenido.json").read_text(encoding="utf-8"))


@pytest.fixture
def casos(contenido):
    return contenido["casos"]


@pytest.fixture
def caso(casos):
    return lambda id_: next(c for c in casos if c["id"] == id_)


@pytest.fixture
def analizar(casos):
    """analizar(texto, canal='correo', recepcion=None, con_base=False) con `hoy` fijo."""
    from app import flujo

    def _analizar(texto, canal="correo", recepcion=HOY, base=None, **kw):
        return flujo.analizar(texto, canal, recepcion, base or [], hoy=kw.pop("hoy", HOY), **kw)
    return _analizar


@pytest.fixture
def memoria(monkeypatch, contenido):
    """Consultas en memoria + entregables locales; devuelve los almacenes (analisis, evaluaciones, paquetes)."""
    import memoria_local
    from app import config, consultas
    monkeypatch.setenv("ENTREGABLES_DIR", str(DEV / "entregables"))
    monkeypatch.setenv("PAQUETES_DIR", str(DEV / ".paquetes_local"))
    config.config.cache_clear()
    almacenes = memoria_local.instalar(consultas, contenido, DEV)
    yield almacenes
    config.config.cache_clear()


@pytest.fixture
def sin_base(memoria):
    """Compatibilidad: consultas.contenido() devuelve el JSON local."""
    return memoria


@pytest.fixture
def cliente(memoria):
    from fastapi.testclient import TestClient
    from app import main
    c = TestClient(main.app)
    c.headers.update({"X-Requested-With": "portal-pulsofv"})
    return c
