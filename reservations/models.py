from django.db import models
from django.conf import settings
import uuid


class Reservation(models.Model):
    STATUT_CHOICES = [
        ('EN_ATTENTE_PAIEMENT', 'En attente de paiement'),
        ('EN_ATTENTE', 'En attente'),
        ('VALIDEE', 'Validée'),
        ('REFUSEE', 'Refusée'),
        ('ANNULEE_CLIENT', 'Annulée par le client'),
        ('ANNULEE_AGENCE', 'Annulée par l\'agence'),
        ('EN_ATTENTE_APPROBATION', 'En attente d\'approbation'),
        ('SUPPRIMEE', 'Supprimée'),
        ('ANNULEE_PAIEMENT_ECHOUE', 'Annulée - paiement échoué'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    voyage = models.ForeignKey('voyages.Voyage', on_delete=models.PROTECT, related_name='reservations')
    client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='reservations')
    siege = models.ForeignKey('voyages.Siege', on_delete=models.PROTECT, related_name='reservations')
    statut = models.CharField(max_length=30, choices=STATUT_CHOICES, default='EN_ATTENTE_PAIEMENT')
    created_at = models.DateTimeField(auto_now_add=True)
    payment_deadline = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'reservations'
        ordering = ['-created_at']

    def __str__(self):
        return f'Réservation {self.id} - {self.client.nom}'