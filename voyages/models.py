from django.db import models
from django.conf import settings
import uuid


class Vehicule(models.Model):
    TYPE_CHOICES = [('STANDARD', 'Standard'), ('VIP', 'VIP')]
    CONFIG_CHOICES = [('4x2', '4x2'), ('2x2', '2x2')]
    STATUT_CHOICES = [('ACTIF', 'Actif'), ('SUSPENDU', 'Suspendu')]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    agence = models.ForeignKey('agences.Agence', on_delete=models.CASCADE, related_name='vehicules')
    immatriculation = models.CharField(max_length=20, unique=True)
    nb_sieges = models.IntegerField()
    type = models.CharField(max_length=10, choices=TYPE_CHOICES, default='STANDARD')
    configuration = models.CharField(max_length=5, choices=CONFIG_CHOICES, default='4x2')
    chauffeur = models.CharField(max_length=150, null=True, blank=True)
    statut = models.CharField(max_length=10, choices=STATUT_CHOICES, default='ACTIF')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'vehicules'

    def __str__(self):
        return f'{self.immatriculation} - {self.agence.nom}'


class VehiculePhoto(models.Model):
    vehicule = models.ForeignKey(Vehicule, on_delete=models.CASCADE, related_name='photos')
    photo = models.ImageField(upload_to='vehicules/photos/')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'vehicule_photos'


class LigneRepetitive(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    agence = models.ForeignKey('agences.Agence', on_delete=models.CASCADE, related_name='lignes')
    ville_depart = models.CharField(max_length=100)
    ville_arrivee = models.CharField(max_length=100)
    jours_autorises = models.JSONField(default=list)
    heure_depart = models.TimeField()
    heure_arrivee = models.TimeField()
    prix = models.DecimalField(max_digits=10, decimal_places=2)
    nb_sieges = models.IntegerField()
    date_debut = models.DateField()
    statut = models.CharField(max_length=10, choices=[('ACTIF', 'Actif'), ('DESACTIVE', 'Désactivé')], default='ACTIF')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'lignes_repetitives'


class DateBloqueeRepetitive(models.Model):
    ligne = models.ForeignKey(LigneRepetitive, on_delete=models.CASCADE, related_name='dates_bloquees')
    date_bloquee = models.DateField()

    class Meta:
        db_table = 'dates_bloquees_repetitives'
        unique_together = ('ligne', 'date_bloquee')


class Voyage(models.Model):
    STATUT_CHOICES = [
        ('OUVERT', 'Ouvert'),
        ('PRESQUE_COMPLET', 'Presque complet'),
        ('COMPLET', 'Complet'),
        ('ANNULE', 'Annulé'),
        ('TERMINE', 'Terminé'),
    ]
    TYPE_CHOICES = [('MANUEL', 'Manuel'), ('REPETITIF', 'Répétitif')]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    agence = models.ForeignKey('agences.Agence', on_delete=models.CASCADE, related_name='voyages')
    bus = models.ForeignKey(Vehicule, on_delete=models.PROTECT, related_name='voyages')
    ville_depart = models.CharField(max_length=100)
    ville_arrivee = models.CharField(max_length=100)
    gare_depart = models.CharField(max_length=200, null=True, blank=True)
    gare_arrivee = models.CharField(max_length=200, null=True, blank=True)
    escales = models.JSONField(default=list)
    date = models.DateField()
    heure_depart = models.TimeField()
    heure_arrivee = models.TimeField()
    prix = models.DecimalField(max_digits=10, decimal_places=2)
    nb_sieges = models.IntegerField()
    distance = models.IntegerField(null=True, blank=True)
    politique_annulation = models.TextField(null=True, blank=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='OUVERT')
    type = models.CharField(max_length=10, choices=TYPE_CHOICES, default='MANUEL')
    ligne_repetitive = models.ForeignKey(LigneRepetitive, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'voyages'
        ordering = ['date', 'heure_depart']

    def __str__(self):
        return f'{self.ville_depart} → {self.ville_arrivee} | {self.date} {self.heure_depart}'

    @property
    def sieges_vendus(self):
        return self.sieges.filter(statut__in=['BLOQUE', 'OCCUPE']).count()

    @property
    def sieges_disponibles(self):
        return self.sieges.filter(statut='LIBRE').count()

    @property
    def taux_remplissage(self):
        if self.nb_sieges == 0:
            return 0
        return (self.sieges_vendus / self.nb_sieges) * 100

    @property
    def commission_par_billet(self):
        from django.conf import settings
        return self.prix * getattr(settings, 'COMMISSION_RATE', 0.05)


class Siege(models.Model):
    STATUT_CHOICES = [
        ('LIBRE', 'Libre'),
        ('TEMPORAIRE', 'Temporaire'),
        ('BLOQUE', 'Bloqué'),
        ('OCCUPE', 'Occupé'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    voyage = models.ForeignKey(Voyage, on_delete=models.CASCADE, related_name='sieges')
    numero = models.CharField(max_length=5)
    statut = models.CharField(max_length=15, choices=STATUT_CHOICES, default='LIBRE')

    class Meta:
        db_table = 'sieges'
        unique_together = ('voyage', 'numero')

    def __str__(self):
        return f'Siège {self.numero} - {self.voyage}'