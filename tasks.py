import time
from celery import Celery

celery_app = Celery(
    "my_worker",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/1"
    )

@celery_app.task
def send_welcome_email(email: str):
    time.sleep(5)
    print(f"Email send to {email}!")
    return "Done"