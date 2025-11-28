# Celery needs a module-level app instance importable as app.worker.celery etc.
from app.worker.tasks import celery  # noqa
