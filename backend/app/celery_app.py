"""Instancia de Celery: Redis como broker y como backend de resultados."""
from celery import Celery

from .config import config

celery = Celery("pulsofv", broker=config().redis_url, backend=config().redis_resultados,
                include=["app.tareas"])
# Límites de tiempo: el blando (45 s) lanza SoftTimeLimitExceeded dentro de la tarea, que la marca como fallida con un
# mensaje genérico; el duro (60 s) mata el proceso si la tarea no reacciona. El visibility_timeout del broker debe ser MAYOR
# que el límite duro (120 s > 60 s): si fuera menor, Redis volvería a entregar una tarea que todavía está corriendo.
LIMITE_BLANDO_S = 45
LIMITE_DURO_S = 60
VISIBILITY_TIMEOUT_S = 120

celery.conf.update(
    task_serializer="json", result_serializer="json", accept_content=["json"],
    # Entrega tardía: la tarea se confirma al terminar, y si el worker muere a mitad (OOM, kill) se rechaza y se reencola
    # en lugar de perderse. Es seguro porque cada tarea es idempotente sobre su propio registro (evaluación o paquete).
    task_acks_late=True, task_reject_on_worker_lost=True, worker_prefetch_multiplier=1,
    task_soft_time_limit=LIMITE_BLANDO_S, task_time_limit=LIMITE_DURO_S,
    broker_transport_options={"visibility_timeout": VISIBILITY_TIMEOUT_S},
    result_expires=3600, broker_connection_retry_on_startup=True,
)
