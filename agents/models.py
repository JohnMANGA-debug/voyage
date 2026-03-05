from django.db import models
import uuid


class Agent(models.Model):
    ROLE_CHOICES = [('AGENT', 'Agent'), ('SCANNER', 'Scanner')]
    STATUT_CHOICES = [('ACTIF', 'Actif'), ('SUSPENDU', 'Suspendu')]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    agence = models.ForeignKey('agences.Agence', on_delete=models.CASCADE, related_name='agents')
    user = models.OneToOneField('authentification.User', on_delete=models.CASCADE, related_name='agent')
    nom = models.CharField(max_length=150)
    email = models.EmailField()
    telephone = models.CharField(max_length=20, null=True, blank=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='AGENT')
    statut = models.CharField(max_length=10, choices=STATUT_CHOICES, default='ACTIF')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'agents'

    def __str__(self):
        return f'{self.nom} - {self.agence.nom}'