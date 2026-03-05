import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')

app = Celery('transport_hub')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

app.conf.beat_schedule = {
    # Expiration session paiement (toutes les minutes)
    'expire-payment-sessions': {
        'task': 'reservations.tasks.expire_payment_sessions',
        'schedule': 60.0,
    },
    # Relance agences H+24 et H+48
    'send-agency-reminders': {
        'task': 'reservations.tasks.send_agency_reminders',
        'schedule': crontab(minute='*/30'),
    },
    # Suppression automatique H+52
    'auto-delete-reservations': {
        'task': 'reservations.tasks.auto_delete_expired_reservations',
        'schedule': crontab(minute='*/15'),
    },
    # Rappels 24h avant départ
    'send-departure-reminders': {
        'task': 'voyages.tasks.send_departure_reminders',
        'schedule': crontab(hour='*/1'),
    },
    # Clôture mensuelle : tourne chaque jour à 23h59
    # La task elle-même vérifie si c'est le dernier jour du mois
    'monthly-commission-close': {
        'task': 'commissions.tasks.monthly_commission_close',
        'schedule': crontab(hour=23, minute=59),
    },
}