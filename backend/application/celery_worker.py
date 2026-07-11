from celery import Celery

def make_celery(app):
    celery = Celery(
        app.import_name,
        backend=app.config['CELERY_RESULT_BACKEND'],
        broker=app.config['CELERY_BROKER_URL']
    )
    celery.conf.update(imports=['application.tasks'])

    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery.Task = ContextTask
    
    # Configure Celery Beat Schedule
    from celery.schedules import crontab
    celery.conf.beat_schedule = {
        'daily-trek-reminders': {
            'task': 'application.tasks.daily_trek_reminders',
            # 'schedule': crontab(hour=8, minute=0), # Every day at 8:00 AM
            'schedule': crontab(minute='*'), # EVERY MINUTE FOR TESTING!
        },
        'monthly-admin-report': {
            'task': 'application.tasks.monthly_admin_report',
            'schedule': crontab(0, 0, day_of_month='11'), # 1st day of every month at midnight
            # 'schedule': crontab(minute='*'), # EVERY MINUTE FOR TESTING!
        },
    }
    celery.conf.timezone = 'UTC'
    
    return celery
