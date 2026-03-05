from django.db import models
import uuid


class Notification(models.Model):
    TYPE_DESTINATAIRE = [
        ('CLIENT', 'Client'),
        ('AGENCE', 'Agence'),
        ('AGENT', 'Agent'),
        ('ADMIN', 'Admin'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    destinataire = models.ForeignKey('authentification.User', on_delete=models.CASCADE, related_name='notifications')
    type_destinataire = models.CharField(max_length=10, choices=TYPE_DESTINATAIRE)
    titre = models.CharField(max_length=200)
    message = models.TextField()
    lu = models.BooleanField(default=False)
    lien = models.CharField(max_length=300, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'notifications'
        ordering = ['-created_at']


class Signalement(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    client = models.ForeignKey('authentification.User', on_delete=models.PROTECT, related_name='signalements')
    agence = models.ForeignKey('agences.Agence', on_delete=models.PROTECT, related_name='signalements')
    reservation = models.ForeignKey('reservations.Reservation', on_delete=models.PROTECT, related_name='signalements')
    motif = models.TextField()
    statut = models.CharField(max_length=10, choices=[('OUVERT', 'Ouvert'), ('TRAITE', 'Traité')], default='OUVERT')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'signalements'