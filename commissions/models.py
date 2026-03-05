from django.db import models
import uuid


class CommissionTransaction(models.Model):
    STATUT_CHOICES = [
        ('DUE', 'Due'),
        ('PAYEE', 'Payée'),
        ('AJUSTEMENT_MANUEL', 'Ajustement manuel'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    agence = models.ForeignKey('agences.Agence', on_delete=models.PROTECT, related_name='commissions')
    reservation = models.ForeignKey('reservations.Reservation', on_delete=models.PROTECT, related_name='commission')
    paiement = models.ForeignKey('paiements.Paiement', on_delete=models.PROTECT, related_name='commission')
    montant = models.DecimalField(max_digits=10, decimal_places=2)
    mois = models.CharField(max_length=7)  # YYYY-MM
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='DUE')
    note_admin = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'commission_transactions'
        ordering = ['-created_at']


class Facture(models.Model):
    STATUT_CHOICES = [
        ('GENEREE', 'Générée'),
        ('ENVOYEE', 'Envoyée'),
        ('PAYEE', 'Payée'),
    ]
    MODE_CHOICES = [
        ('EN_LIGNE', 'En ligne'),
        ('HORS_PLATEFORME', 'Hors plateforme'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    agence = models.ForeignKey('agences.Agence', on_delete=models.PROTECT, related_name='factures')
    mois = models.CharField(max_length=7)
    montant_total_commissions = models.DecimalField(max_digits=10, decimal_places=2)
    pdf_url = models.CharField(max_length=500, null=True, blank=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='GENEREE')
    mode_paiement = models.CharField(max_length=20, choices=MODE_CHOICES, null=True, blank=True)
    frais_transfert_admin = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    montant_net_recu_admin = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    paiement_id_externe = models.CharField(max_length=200, null=True, blank=True)
    generated_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    confirmed_by_admin_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'factures'
        unique_together = ('agence', 'mois')