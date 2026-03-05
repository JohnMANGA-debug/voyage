from django.db import models
import uuid


class Ticket(models.Model):
    STATUT_CHOICES = [
        ('ACTIF', 'Actif'),
        ('EMBARQUE', 'Embarqué'),
        ('INVALIDE', 'Invalide'),
        ('EXPIRE', 'Expiré'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    reservation = models.OneToOneField('reservations.Reservation', on_delete=models.PROTECT, related_name='ticket')
    qr_code_token = models.CharField(max_length=200, unique=True)
    pdf_url = models.CharField(max_length=500, null=True, blank=True)
    statut = models.CharField(max_length=10, choices=STATUT_CHOICES, default='ACTIF')
    generated_at = models.DateTimeField(auto_now_add=True)
    scanned_at = models.DateTimeField(null=True, blank=True)
    scanned_by = models.ForeignKey('agents.Agent', on_delete=models.SET_NULL, null=True, blank=True, related_name='scans')

    class Meta:
        db_table = 'tickets'