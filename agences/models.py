from django.db import models
from django.conf import settings
import uuid


class Agence(models.Model):
    STATUT_KYC = [
        ('EN_ATTENTE', 'En attente'),
        ('VALIDE', 'Validé'),
        ('REFUSE', 'Refusé'),
    ]
    STATUT_COMPTE = [
        ('ACTIF', 'Actif'),
        ('BLOQUE', 'Bloqué'),
        ('SUSPENDU', 'Suspendu'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='agence')
    nom = models.CharField(max_length=200)
    email_pro = models.EmailField(unique=True)
    telephone_pro = models.CharField(max_length=20, unique=True)
    numero_wave = models.CharField(max_length=20, null=True, blank=True)
    numero_orange_money = models.CharField(max_length=20, null=True, blank=True)
    statut_kyc = models.CharField(max_length=20, choices=STATUT_KYC, default='EN_ATTENTE')
    statut_compte = models.CharField(max_length=20, choices=STATUT_COMPTE, default='ACTIF')
    mode_auto_validation = models.BooleanField(default=False)
    taux_remboursement = models.IntegerField(default=100)
    doc_rccm = models.FileField(upload_to='agences/docs/', null=True, blank=True)
    doc_ninea = models.FileField(upload_to='agences/docs/', null=True, blank=True)
    doc_assurance = models.FileField(upload_to='agences/docs/', null=True, blank=True)
    doc_autorisation = models.FileField(upload_to='agences/docs/', null=True, blank=True)
    motif_refus = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    validated_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'agences'

    def __str__(self):
        return self.nom


class AdminConfig(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    numero_wave_admin = models.CharField(max_length=20, null=True, blank=True)
    numero_om_admin = models.CharField(max_length=20, null=True, blank=True)
    taux_commission = models.DecimalField(max_digits=5, decimal_places=2, default=5.00)
    delai_suppression_reservation = models.IntegerField(default=52)
    delai_session_paiement = models.IntegerField(default=15)
    seuil_presque_complet = models.IntegerField(default=70)
    taux_remboursement_minimum = models.IntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'admin_config'

    def __str__(self):
        return f'Config Admin (commission: {self.taux_commission}%)'