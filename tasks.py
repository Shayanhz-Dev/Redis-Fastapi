from celery import Celery
import time

celery_app = Celery(
    "my_worker",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/1"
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