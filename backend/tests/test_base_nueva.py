"""Contratos operativos y de integración de la base del portal."""
import json
import re
import tomllib
from types import SimpleNamespace

from app import consultas, db
from app.celery_app import celery
from app.consultas import VIGENCIA_PAQUETE_SEGUNDOS
from conftest import DEV


def test_el_pool_usa_keepalives_y_admite_conexion_mediante_pooler(monkeypatch):
    class Pool:
        check_connection = object()

        def __init__(self, dsn, **opciones):
            self.dsn, self.opciones = dsn, opciones

    monkeypatch.setattr(db, "_pool", None)
    monkeypatch.setattr(db, "config", lambda: SimpleNamespace(database_url="postgresql://local/prueba"))
    monkeypatch.setattr(db, "ConnectionPool", Pool)
    pool = db.pool()
    params = pool.opciones["kwargs"]
    assert pool is db.pool()
    assert pool.opciones["max_size"] == 5
    assert pool.opciones["check"] is Pool.check_connection
    assert params["prepare_threshold"] is None
    assert params["connect_timeout"] == pool.opciones["timeout"] == 10
    assert (params["keepalives"], params["keepalives_idle"], params["keepalives_interval"], params["keepalives_count"]) == (1, 30, 10, 3)


def test_la_entrega_tardia_se_reencola_si_el_worker_se_pierde():
    cfg = celery.conf
    assert cfg.task_acks_late and cfg.task_reject_on_worker_lost
    assert cfg.worker_prefetch_multiplier == 1
    assert 0 < cfg.task_soft_time_limit < cfg.task_time_limit < cfg.broker_transport_options["visibility_timeout"]
    assert cfg.broker_transport_options["visibility_timeout"] < VIGENCIA_PAQUETE_SEGUNDOS


def test_una_evaluacion_ya_completada_conserva_el_resultado_ante_una_entrega_tardia(memoria):
    eid = consultas.crear_evaluacion()["id"]
    primero = {"duracion_ms": 3}
    consultas.completar_evaluacion(eid, primero)
    consultas.fallar_evaluacion(eid, "falló una entrega tardía")
    consultas.completar_evaluacion(eid, {"duracion_ms": 4})
    assert consultas.evaluacion(eid)["estado"] == "completada"
    assert consultas.evaluacion(eid)["resultado"] == primero


def test_migracion_limita_al_rol_y_revoca_service_role_solo_en_su_esquema():
    sql = (DEV / "db/migraciones/002_seguridad.sql").read_text().lower()
    assert "alter role pulsofv_app connection limit 25" in sql
    assert "alter role pulsofv_app set statement_timeout = '15s'" in sql
    assert "alter role pulsofv_app set lock_timeout = '5s'" in sql
    m = re.search(r"set idle_in_transaction_session_timeout = '(\d+)s'", sql)
    assert m and int(m.group(1)) > celery.conf.task_time_limit
    assert "revoke all on schema pulsofv from service_role" in sql
    assert "revoke all on pulsofv.%i from service_role" in sql
    assert "revoke all on sequence pulsofv.%i from service_role" in sql
    assert "from public, anon, authenticated" in sql
    assert "alter table pulsofv.%i force row level security" in sql


def test_traefik_swarm_selecciona_la_red_correcta_para_web_y_api():
    stack = (DEV / "deploy/stack.yml").read_text()
    assert stack.count("traefik.swarm.network=iagenteknet") == 2
    assert "traefik.docker.network" not in stack


def test_nginx_incluye_mantenimiento_y_cabeceras_para_portal_y_figuras():
    frontend = DEV / "frontend"
    nginx = (frontend / "nginx.conf").read_text()
    assert "error_page 500 502 503 504 /50x.html;" in nginx
    assert re.search(r"location = /50x\.html\s*\{[^}]*\binternal;", nginx)
    assert "COPY frontend/50x.html /usr/share/nginx/html/50x.html" in (frontend / "Dockerfile").read_text()
    for nombre in ("seguridad-headers.conf", "seguridad-headers-figura.conf"):
        assert 'add_header X-Robots-Tag "noindex, nofollow" always;' in (frontend / nombre).read_text()


def test_herramientas_y_controles_versionados_con_version_fijada():
    opciones = json.loads((DEV / ".specify/init-options.json").read_text())
    assert opciones["speckit_version"] == "1.2.2"
    assert re.search(r"^  version: 6\.12\.4$", (DEV / "_bmad/_config/manifest.yaml").read_text(), re.M)
    ci = (DEV / ".github/workflows/ci.yml").read_text()
    assert all(len(sha) == 40 for sha in re.findall(r"uses: [^@\s]+@([^\s]+)", ci))
    assert "bash scripts/verificar.sh" in ci
    assert re.search(r'BETTERLEAKS_SHA256: "[0-9a-f]{64}"', ci)
    assert "fetch-depth: 0" in ci and "--redact" in ci
    assert tomllib.loads((DEV / ".betterleaks.toml").read_text())["extend"]["useDefault"]
