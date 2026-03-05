from django.db import models
import uuid


class Litige(models.Model):
    TYPE_CHOICES = [
        ('REMBOURSEMENT_SOLDE_INSUFFISANT', 'Remboursement - Solde insuffisant'),
        ('ANNULATION_CONTESTEE', 'Annulation contestée'),
    ]
    STATUT_CHOICES = [
        ('OUVERT', 'Ouvert'),
        ('EN_COURS', 'En cours'),
        ('RESOLU', 'Résolu'),
        ('CLASSE', 'Classé'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    type = models.CharField(max_length=40, choices=TYPE_CHOICES)
    remboursement = models.ForeignKey('remboursements.Remboursement', on_delete=models.PROTECT, null=True, blank=True, related_name='litiges')
    reservation = models.ForeignKey('reservations.Reservation', on_delete=models.PROTECT, related_name='litiges')
    client = models.ForeignKey('authentification.User', on_delete=models.PROTECT, related_name='litiges')
    agence = models.ForeignKey('agences.Agence', on_delete=models.PROTECT, related_name='litiges')
    montant_concerne = models.DecimalField(max_digits=10, decimal_places=2)
    statut = models.CharField(max_length=10, choices=STATUT_CHOICES, default='OUVERT')
    admin_note = models.TextField(null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'litiges'
        ordering = ['-created_at']