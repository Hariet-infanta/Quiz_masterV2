import eventlet
eventlet.monkey_patch()
from celery import Celery
from celery.schedules import crontab

# Create the Celery app
celery = Celery(
    'quizmaster',
    broker='redis://localhost:6379/0',
    backend='redis://localhost:6379/0'
)

# Basic configuration
celery.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
)

# Celery Beat schedule
celery.conf.beat_schedule = {
    'daily-user-reminder': {
        'task': 'task.send_daily_reminders',
        'schedule': crontab(hour=18, minute=0),  # Every day at 6 PM
    },
    'monthly-activity-report': {
        'task': 'task.send_monthly_report',
        'schedule': crontab(day_of_month=1, hour=9, minute=0),  # 9 AM on 1st of each month
    }
}
