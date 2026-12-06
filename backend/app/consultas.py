"""Consultas SQL a las tablas del esquema pulsofv de Supabase maestría."""
from .db import todos, uno


# ── Contenido académico (una fila con todo lo que sale de fuente/contenido.py y fuente/casos_muestra.py) ──
def contenido() -> dict | None:
    fila = uno("select datos, actualizado_en from pulsofv.contenido where id = 'actividad1'")
    return {**fila["datos"], "actualizado_en": fila["actualizado_en"]} if fila else None


# ── Análisis del simulador: solo agregados anónimos, nunca el texto ───────────────────────────────────────
def registrar_analisis(canal: str, resumen: dict, huella: str) -> None:
    uno("""insert into pulsofv.analisis (canal, veredicto, caso_valido, grave, posible_duplicado, prioridad, huella)
           values (%s, %s, %s, %s, %s, %s, %s) returning id""",
        (canal, resumen["veredicto_triage"], resumen["caso_valido"], resumen["grave"], resumen["posible_duplicado"],
         resumen["prioridad"], huella))


def total_analisis() -> int:
    return uno("select count(*) as n from pulsofv.analisis")["n"]


def purgar_analisis(conservar: int = 5000) -> None:
    uno("""with viejos as (select id from pulsofv.analisis order by creado_en desc offset %s)
           delete from pulsofv.analisis where id in (select id from viejos) returning 1""", (conservar,))


# ── Evaluaciones en lote de los casos de muestra ───────────────────────────────────────────────────────────
def crear_evaluacion() -> dict:
    return uno("insert into pulsofv.evaluaciones default values returning id::text, estado")


def asignar_tarea_evaluacion(eid: str, task_id: str) -> None:
    uno("update pulsofv.evaluaciones set task_id = %s where id = %s returning id", (task_id, eid))


def completar_evaluacion(eid: str, resultado: dict) -> None:
    from psycopg.types.json import Jsonb
    uno("""update pulsofv.evaluaciones set estado = 'completada', resultado = %s, duracion_ms = %s,
           completado_en = now() where id = %s returning id""", (Jsonb(resultado), resultado["duracion_ms"], eid))


def fallar_evaluacion(eid: str, error: str) -> None:
    uno("""update pulsofv.evaluaciones set estado = 'error', error = %s, completado_en = now()
           where id = %s returning id""", (error, eid))


_COLS_EVAL = "id::text, estado, resultado, error, duracion_ms, creado_en, completado_en"


def evaluacion(eid: str) -> dict | None:
    return uno(f"select {_COLS_EVAL} from pulsofv.evaluaciones where id = %s", (eid,))


def ultima_evaluacion() -> dict | None:
    return uno(f"select {_COLS_EVAL} from pulsofv.evaluaciones where estado = 'completada' order by creado_en desc limit 1")


def purgar_evaluaciones(conservar: int = 100) -> None:
    uno("""with viejas as (select id from pulsofv.evaluaciones order by creado_en desc offset %s)
           delete from pulsofv.evaluaciones where id in (select id from viejas) returning 1""", (conservar,))


# ── Entregables y paquetes ──────────────────────────────────────────────────
def entregables() -> list[dict]:
    return todos("select ruta, nombre, tipo, criterio, detalle, bytes, sha256 from pulsofv.entregables order by orden, ruta")


def entregable_por_ruta(ruta: str) -> dict | None:
    return uno("select ruta from pulsofv.entregables where ruta = %s", (ruta,))


def crear_paquete() -> dict:
    return uno("insert into pulsofv.paquetes default values returning id::text, estado")


def asignar_tarea_paquete(pid: str, task_id: str) -> None:
    uno("update pulsofv.paquetes set task_id = %s where id = %s returning id", (task_id, pid))


def completar_paquete(pid: str, archivo: str, n: int, bytes_: int, sha: str) -> None:
    uno("""update pulsofv.paquetes set estado = 'completada', archivo = %s, n_archivos = %s, bytes = %s,
           sha256 = %s, completado_en = now() where id = %s returning id""", (archivo, n, bytes_, sha, pid))


def fallar_paquete(pid: str, error: str) -> None:
    uno("""update pulsofv.paquetes set estado = 'error', error = %s, completado_en = now()
           where id = %s returning id""", (error, pid))


_COLS_PAQUETE = "id::text, estado, archivo, n_archivos, bytes, sha256, error, creado_en, completado_en"


def paquete(pid: str) -> dict | None:
    return uno(f"select {_COLS_PAQUETE} from pulsofv.paquetes where id = %s", (pid,))


def paquete_en_curso() -> dict | None:
    return uno(f"""select {_COLS_PAQUETE} from pulsofv.paquetes
                   where estado = 'pendiente' and creado_en > now() - interval '2 minutes'
                   order by creado_en desc limit 1""")


def ultimo_paquete() -> dict | None:
    return uno(f"""select {_COLS_PAQUETE} from pulsofv.paquetes where estado = 'completada'
                   order by completado_en desc limit 1""")


def paquetes_recientes(n: int = 5) -> list[dict]:
    return todos(f"select {_COLS_PAQUETE} from pulsofv.paquetes order by creado_en desc limit %s", (n,))


def purgar_paquetes(conservar: int) -> None:
    uno("""with viejos as (select id from pulsofv.paquetes order by creado_en desc offset %s)
           delete from pulsofv.paquetes where id in (select id from viejos) returning 1""", (conservar,))
