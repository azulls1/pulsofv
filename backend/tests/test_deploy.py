"""Regresiones de configuración y fragmentos Bash, sin ejecutar el despliegue."""
import re
import subprocess

from conftest import DEV


def test_la_migracion_fallida_interrumpe_el_despliegue():
    script = (DEV / "deploy/deploy.sh").read_text()
    inicio = script.index("psql_ < db/migraciones/001_esquema.sql")
    fin = script.index('echo "── Imágenes"', inicio)
    prueba = """
set -euo pipefail
PULSOFV_DB_PASSWORD=valor_de_prueba
psql_() {
    cat >/dev/null
    [[ "$#" == 0 ]] && return 0
    echo "NOTICE: aviso de prueba"
    echo "ERROR: migración fallida" >&2
    return 17
}
""" + script[inicio:fin] + "echo continuó"
    r = subprocess.run(["bash", "-c", prueba], cwd=DEV, capture_output=True, text=True)
    assert r.returncode == 17
    assert "ERROR: migración fallida" in r.stdout + r.stderr
    assert "NOTICE" not in r.stdout + r.stderr
    assert "continuó" not in r.stdout


def test_el_esquema_protege_todas_las_tablas_antes_de_confirmar():
    sql = (DEV / "db/migraciones/001_esquema.sql").read_text().lower()
    transaccion = sql.partition("begin;")[2].partition("commit;")[0]
    tablas = re.findall(r"create table if not exists (pulsofv\.\w+)", transaccion)
    assert tablas
    for tabla in tablas:
        assert f"alter table {tabla} enable row level security" in transaccion
    assert re.search(r"revoke all on all tables in schema pulsofv from (?:public, )?anon, authenticated;", transaccion)


def test_redis_conserva_datos_y_rechaza_escrituras_si_se_llena():
    stack = (DEV / "deploy/stack.yml").read_text()
    redis = stack.split("\n  redis:\n", 1)[1].split("\n  web:\n", 1)[0]
    assert '"--maxmemory-policy", "noeviction"' in redis
    assert '"--appendonly", "yes"' in redis
    assert "volumes: [redis_datos:/data]" in redis
    assert "\n  redis_datos:" in stack.split("\nvolumes:\n", 1)[1]


def test_la_verificacion_http_aborta_si_web_o_api_no_levantan():
    script = (DEV / "deploy/deploy.sh").read_text()
    inicio = script.index('echo "── Contenido servido"')
    fin = script.index("\nREMOTO", inicio)
    prueba = """
set -euo pipefail
DOMINIO=portal.ejemplo.invalid
sleep() { :; }
curl() {
    echo "$*"
    if [[ "${*: -1}" == "$URL_FALLIDA" && " $* " == *" --fail "* ]]; then
        return 22
    fi
}
""" + script[inicio:fin]
    urls = ["/", "/api/health"]
    for sufijo in ("", *urls):
        url_fallida = f"https://portal.ejemplo.invalid{sufijo}" if sufijo else ""
        r = subprocess.run(["bash", "-c", f"URL_FALLIDA='{url_fallida}'\n{prueba}"],
                           cwd=DEV, capture_output=True, text=True)
        assert r.returncode == (22 if sufijo else 0)
        if not sufijo:
            llamadas = [linea for linea in r.stdout.splitlines() if "https://" in linea]
            assert len(llamadas) == 2
            for llamada, ruta in zip(llamadas, urls):
                assert "--fail --retry 10 --retry-delay 3 --retry-all-errors" in llamada
                assert llamada.endswith(f"https://portal.ejemplo.invalid{ruta}")
