"""
Celery configuration for async tasks
"""
import os
from celery import Celery
from celery.schedules import crontab

# Set default Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'agrobid_backend.settings')

app = Celery('agrobid_backend')

# Load config from Django settings with CELERY namespace
app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-discover tasks in all installed apps
app.autodiscover_tasks()


# Celery Beat schedule for periodic tasks
app.conf.beat_schedule = {
    'close-expired-auctions': {
        'task': 'bidding.tasks.close_expired_auctions',
        'schedule': crontab(minute='*/5'),  # Run every 5 minutes
    },
    'send-auction-ending-reminders': {
        'task': 'bidding.tasks.send_auction_ending_reminders',
        'schedule': crontab(minute='*/15'),  # Run every 15 minutes
    },
}


@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')
