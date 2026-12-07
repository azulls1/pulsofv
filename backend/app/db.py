"""Pool de conexiones a Postgres (Supabase maestría) con filas como diccionarios."""
from contextlib import contextmanager

from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from .config import config

_pool: ConnectionPool | None = None

# Parámetros de cada conexión. Los keepalives de TCP detectan en ~60 s (30 + 3 × 10) una conexión muerta tras un corte de
# red o un reinicio de la base; sin ellos el pool la seguiría entregando. `prepare_threshold=None` desactiva las sentencias
# preparadas del lado del servidor: son incompatibles con un pooler en modo transacción (Supavisor/pgbouncer) y con
# reinicios del backend, y aquí las consultas son pocas y simples.
PARAMETROS_CONEXION = {
    "row_factory": dict_row, "autocommit": True, "prepare_threshold": None,
    "connect_timeout": 10, "keepalives": 1, "keepalives_idle": 30, "keepalives_interval": 10, "keepalives_count": 3,
}


def pool() -> ConnectionPool:
    global _pool
    if _pool is None:
        _pool = ConnectionPool(config().database_url, min_size=1, max_size=5, open=True,
                               timeout=10, max_idle=300, max_lifetime=1800, check=ConnectionPool.check_connection,
                               kwargs=PARAMETROS_CONEXION)
    return _pool


@contextmanager
def cursor():
    with pool().connection() as conn, conn.cursor() as cur:
        yield cur


def todos(sql: str, params: tuple | dict = ()) -> list[dict]:
    with cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchall()


def uno(sql: str, params: tuple | dict = ()) -> dict | None:
    with cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchone()


def cerrar() -> None:
    if _pool is not None:
        _pool.close()
