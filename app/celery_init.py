from celery import Celery

# Celery Initialization
celery = Celery(
    "python_fastapi",
    broker="pyamqp://guest:guest@localhost//",  # RabbitMQ broker URL: (pyamqp is rabbitmq protocol, guest:guest is default username and password for rabbitmq, localhost is the RabbitMQ server running on your machine)
    backend="rpc://",  # Use RPC for the backend to store results
)


# Load tasks from all modules automatically
celery.autodiscover_tasks(["app.face_detection"])