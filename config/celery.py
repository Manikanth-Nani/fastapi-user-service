from celery import Celery
from .settings import settings

# celery_app = Celery(
#     "celery_workers",
#     broker=BROKER_URL,
#     backend=RESULT_BACKEND,
# )

celery_app = Celery(
    "celery_workers",
    broker=settings.RABBITMQ_URL,     # RabbitMQ used as broker
    backend=settings.REDIS_URL        # Redis used as result backend
)

# Celery configuration
celery_app.conf.update(
    task_track_started=True,
    task_serializer='json',
    result_serializer='json',
    accept_content=['json'],
    result_persistent=True,
    worker_send_task_events=False,
    worker_prefetch_multiplier=1,
    timezone="UTC",
    enable_utc=True,
    task_routes={
        'celery_tasks.task.send_email': {'queue': 'email_queue'},
        'celery_tasks.task.ingest_document': {'queue': 'ingest_document'}
    },
    broker_connection_retry_on_startup=True,
    broker_heartbeat=30,              # Better stability for RabbitMQ
    broker_pool_limit=10
)

# # Celery configuration
# celery_app.conf.update(
#     task_serializer="json",
#     result_serializer="json",
#     accept_content=["json"],
#     timezone="UTC",
#     enable_utc=True,
#     broker_connection_retry_on_startup=True,
#     broker_heartbeat=30,              # Better stability for RabbitMQ
#     broker_pool_limit=10
# )
