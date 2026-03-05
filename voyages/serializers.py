from rest_framework import serializers
from .models import Voyage, Vehicule, VehiculePhoto, Siege, LigneRepetitive
from agences.serializers import AgencePublicSerializer
from django.conf import settings


class VehiculePhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = VehiculePhoto
        fields = ['id', 'photo']


class VehiculeSerializer(serializers.ModelSerializer):
    photos = VehiculePhotoSerializer(many=True, read_only=True)
    photos_upload = serializers.ListField(
        child=serializers.ImageField(), write_only=True, required=False
    )

    class Meta:
        model = Vehicule
        fields = ['id', 'immatriculation', 'nb_sieges', 'type',
                  'configuration', 'chauffeur', 'statut', 'photos', 'photos_upload', 'created_at']
        read_only_fields = ['id', 'created_at']

    def validate_nb_sieges(self, value):
        if value < 4:
            raise serializers.ValidationError('Nombre minimum de sièges : 4.')
        return value

    def create(self, validated_data):
        photos_data = validated_data.pop('photos_upload', [])
        vehicule = Vehicule.objects.create(**validated_data)
        for photo in photos_data[:4]:
            VehiculePhoto.objects.create(vehicule=vehicule, photo=photo)
        return vehicule

    def update(self, instance, validated_data):
        photos_data = validated_data.pop('photos_upload', [])
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if photos_data:
            instance.photos.all().delete()
            for photo in photos_data[:4]:
                VehiculePhoto.objects.create(vehicule=instance, photo=photo)
        return instance


class SiegeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Siege
        fields = ['id', 'numero', 'statut']


class VoyageListSerializer(serializers.ModelSerializer):
    """Serializer léger pour listes"""
    agence = AgencePublicSerializer(read_only=True)
    sieges_disponibles = serializers.ReadOnlyField()
    sieges_vendus = serializers.ReadOnlyField()
    taux_remplissage = serializers.ReadOnlyField()
    commission = serializers.SerializerMethodField()
    total_client = serializers.SerializerMethodField()

    class Meta:
        model = Voyage
        fields = [
            'id', 'agence', 'ville_depart', 'ville_arrivee',
            'gare_depart', 'gare_arrivee', 'escales',
            'date', 'heure_depart', 'heure_arrivee',
            'prix', 'statut', 'type', 'nb_sieges',
            'sieges_disponibles', 'sieges_vendus', 'taux_remplissage',
            'commission', 'total_client'
        ]

    def get_commission(self, obj):
        rate = getattr(settings, 'COMMISSION_RATE', 0.05)
        return round(float(obj.prix) * rate, 2)

    def get_total_client(self, obj):
        rate = getattr(settings, 'COMMISSION_RATE', 0.05)
        return round(float(obj.prix) * (1 + rate), 2)


class VoyageDetailSerializer(serializers.ModelSerializer):
    """Serializer complet avec plan de sièges"""
    agence = AgencePublicSerializer(read_only=True)
    sieges = SiegeSerializer(many=True, read_only=True)
    sieges_disponibles = serializers.ReadOnlyField()
    sieges_vendus = serializers.ReadOnlyField()
    taux_remplissage = serializers.ReadOnlyField()
    commission = serializers.SerializerMethodField()
    total_client = serializers.SerializerMethodField()
    bus = VehiculeSerializer(read_only=True)

    class Meta:
        model = Voyage
        fields = '__all__'

    def get_commission(self, obj):
        rate = getattr(settings, 'COMMISSION_RATE', 0.05)
        return round(float(obj.prix) * rate, 2)

    def get_total_client(self, obj):
        rate = getattr(settings, 'COMMISSION_RATE', 0.05)
        return round(float(obj.prix) * (1 + rate), 2)


class VoyageCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Voyage
        fields = [
            'bus', 'ville_depart', 'ville_arrivee',
            'gare_depart', 'gare_arrivee', 'escales',
            'date', 'heure_depart', 'heure_arrivee',
            'prix', 'nb_sieges', 'distance', 'politique_annulation'
        ]

    def validate_bus(self, value):
        agence = self.context['request'].user.agence
        if value.agence != agence:
            raise serializers.ValidationError('Ce véhicule ne vous appartient pas.')
        if value.statut != 'ACTIF':
            raise serializers.ValidationError('Ce véhicule est suspendu.')
        return value

    def validate_nb_sieges(self, value):
        bus = self.initial_data.get('bus')
        if bus:
            try:
                vehicule = Vehicule.objects.get(id=bus)
                if value > vehicule.nb_sieges:
                    raise serializers.ValidationError(
                        f'Le bus a {vehicule.nb_sieges} sièges maximum.'
                    )
            except Vehicule.DoesNotExist:
                pass
        return value

    def create(self, validated_data):
        agence = self.context['request'].user.agence
        voyage = Voyage.objects.create(agence=agence, **validated_data)
        self._creer_sieges(voyage)
        return voyage

    def _creer_sieges(self, voyage):
        config = voyage.bus.configuration
        nb = voyage.nb_sieges
        sieges = []
        if config == '4x2':
            rangees = (nb + 3) // 4
            for r in range(rangees):
                for col in ['A', 'B', 'C', 'D']:
                    num = r * 4 + ['A', 'B', 'C', 'D'].index(col) + 1
                    if num <= nb:
                        sieges.append(Siege(voyage=voyage, numero=f'{col}{r+1}'))
        else:
            rangees = (nb + 1) // 2
            for r in range(rangees):
                for col in ['A', 'B']:
                    num = r * 2 + ['A', 'B'].index(col) + 1
                    if num <= nb:
                        sieges.append(Siege(voyage=voyage, numero=f'{col}{r+1}'))
        Siege.objects.bulk_create(sieges)