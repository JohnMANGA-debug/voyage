from django.db import models
from django.conf import settings
import uuid


class Paiement(models.Model):
    MOYEN_CHOICES = [('WAVE', 'Wave'), ('ORANGE_MONEY', 'Orange Money')]
    STATUT_CHOICES = [
        ('EN_ATTENTE', 'En attente'),
        ('CONFIRME', 'Confirmé'),
        ('ECHOUE', 'Échoué'),
        ('EXPIRE', 'Expiré'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    reservation = models.OneToOneField('reservations.Reservation', on_delete=models.PROTECT, related_name='paiement')
    client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='paiements')
    agence = models.ForeignKey('agences.Agence', on_delete=models.PROTECT, related_name='paiements')
    prix_billet = models.DecimalField(max_digits=10, decimal_places=2)
    montant_commission = models.DecimalField(max_digits=10, decimal_places=2)
    frais_transfert_client = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    montant_total_paye = models.DecimalField(max_digits=10, decimal_places=2)
    moyen = models.CharField(max_length=15, choices=MOYEN_CHOICES)
    numero_telephone_client = models.CharField(max_length=20)
    numero_compte_agence = models.CharField(max_length=20)
    payment_id_externe = models.CharField(max_length=200, unique=True)
    statut = models.CharField(max_length=15, choices=STATUT_CHOICES, default='EN_ATTENTE')
    webhook_data = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    failed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'paiements'
        ordering = ['-created_at']

    def __str__(self):
        return f'Paiement {self.payment_id_externe} - {self.statut}'