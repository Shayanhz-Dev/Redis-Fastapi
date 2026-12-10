import os
from celery import Celery
import time

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_URL = f"redis://{REDIS_HOST}:6379/0"

celery_app = Celery(
    "my_worker",
    broker=REDIS_URL,
    backend=REDIS_URL
    )

@celery_app.task(
        autoretry_for=(ConnectionError,),
        retry_kwargs={"max_retries": 3, "countdown":5})
def send_welcome_email(email: str):
        time.sleep(5)
        print(f"Email send to {email}!")
        return "Done"

@celery_app.task()
def cleanup_temp_data():
        print("Cleaning up temoporary data...")
        return "Cleaned"

celery_app.conf.beat_schedule = {
        "cleanup-every-10-seconds": {
                "task": "tasks.cleanup_temp_data",
                "schedule": 10.0
        }
}