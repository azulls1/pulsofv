# -*- coding: utf-8 -*-
"""Servidor local de desarrollo SIN Postgres ni Redis: la misma API (backend/app) con las consultas en memoria
(el contenido sale de fuente/contenido.json) y Celery en modo inmediato. Solo para probar el portal en local.

Uso:  backend/.venv/bin/python scripts/servidor_local.py      (API en http://127.0.0.1:8000)
      cd frontend && npx ng serve --proxy-config proxy.local.json
"""
import json
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "backend"))
sys.path.insert(0, str(RAIZ / "scripts"))
os.environ.setdefault("ENTREGABLES_DIR", str(RAIZ / "entregables"))
os.environ.setdefault("PAQUETES_DIR", str(RAIZ / ".paquetes_local"))
os.environ.setdefault("DATABASE_URL", "postgresql://local/sin-base")

import memoria_local  # noqa: E402
from app import consultas  # noqa: E402
from app.celery_app import celery  # noqa: E402

celery.conf.update(task_always_eager=True, task_store_eager_result=False)
memoria_local.instalar(consultas, json.loads((RAIZ / "fuente" / "contenido.json").read_text(encoding="utf-8")), RAIZ)

if __name__ == "__main__":
    import uvicorn
    from app import main
    main.health = lambda: {"status": "ok", "db": "memoria", "redis": "inmediato"}
    uvicorn.run(main.app, host="127.0.0.1", port=int(os.getenv("PUERTO", "8000")))
