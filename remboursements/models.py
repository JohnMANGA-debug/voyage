from django.db import models
import uuid


class Remboursement(models.Model):
    MOTIF_CHOICES = [
        ('ANNULATION_CLIENT_EN_ATTENTE', 'Annulation client - En attente'),
        ('ANNULATION_CLIENT_VALIDEE', 'Annulation client - Validée'),
        ('REFUS_AGENCE', 'Refus agence'),
        ('ANNULATION_VOYAGE_AGENCE', 'Annulation voyage agence'),
        ('SUPPRESSION_AUTOMATIQUE_H52', 'Suppression automatique H+52'),
    ]
    CHARGE_FRAIS_CHOICES = [('CLIENT', 'Client'), ('AGENCE', 'Agence')]
    MOYEN_CHOICES = [('WAVE', 'Wave'), ('ORANGE_MONEY', 'Orange Money')]
    STATUT_CHOICES = [
        ('EN_ATTENTE', 'En attente'),
        ('CONFIRME', 'Confirmé'),
        ('ECHOUE', 'Échoué'),
        ('CLASSE', 'Classé'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    reservation = models.ForeignKey('reservations.Reservation', on_delete=models.PROTECT, related_name='remboursements')
    paiement = models.ForeignKey('paiements.Paiement', on_delete=models.PROTECT, related_name='remboursements')
    client = models.ForeignKey('authentification.User', on_delete=models.PROTECT, related_name='remboursements')
    agence = models.ForeignKey('agences.Agence', on_delete=models.PROTECT, related_name='remboursements')
    motif = models.CharField(max_length=40, choices=MOTIF_CHOICES)
    montant_billet = models.DecimalField(max_digits=10, decimal_places=2)
    taux_remboursement_applique = models.IntegerField(default=100)
    montant_brut_rembourse = models.DecimalField(max_digits=10, decimal_places=2)
    charge_frais = models.CharField(max_length=10, choices=CHARGE_FRAIS_CHOICES)
    frais_transfert_retour = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    montant_net_client = models.DecimalField(max_digits=10, decimal_places=2)
    moyen = models.CharField(max_length=15, choices=MOYEN_CHOICES)
    numero_agence_debite = models.CharField(max_length=20)
    numero_client_credite = models.CharField(max_length=20)
    remboursement_id_externe = models.CharField(max_length=200, null=True, blank=True)
    statut = models.CharField(max_length=15, choices=STATUT_CHOICES, default='EN_ATTENTE')
    created_at = models.DateTimeField(auto_now_add=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    failed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'remboursements'
        ordering = ['-created_at']