from rest_framework import serializers
from .models import Agence, AdminConfig
from authentification.serializers import UserProfileSerializer


class AgencePublicSerializer(serializers.ModelSerializer):
    """Serializer public — infos visibles par les clients"""
    class Meta:
        model = Agence
        fields = ['id', 'nom', 'telephone_pro', 'taux_remboursement', 'statut_compte']


class AgenceDetailSerializer(serializers.ModelSerializer):
    """Serializer complet pour l'agence elle-même et l'admin"""
    user = UserProfileSerializer(read_only=True)

    class Meta:
        model = Agence
        fields = [
            'id', 'user', 'nom', 'email_pro', 'telephone_pro',
            'numero_wave', 'numero_orange_money',
            'statut_kyc', 'statut_compte',
            'mode_auto_validation', 'taux_remboursement',
            'doc_rccm', 'doc_ninea', 'doc_assurance', 'doc_autorisation',
            'motif_refus', 'created_at', 'validated_at'
        ]
        read_only_fields = ['id', 'statut_kyc', 'statut_compte', 'motif_refus', 'created_at', 'validated_at']


class AgenceSettingsSerializer(serializers.ModelSerializer):
    """Mise à jour des paramètres agence"""
    class Meta:
        model = Agence
        fields = ['mode_auto_validation', 'taux_remboursement', 'numero_wave', 'numero_orange_money']

    def validate_taux_remboursement(self, value):
        from .models import AdminConfig
        config = AdminConfig.objects.first()
        minimum = config.taux_remboursement_minimum if config else 0
        if value < minimum:
            raise serializers.ValidationError(f'Le taux minimum est {minimum}%.')
        if value > 100:
            raise serializers.ValidationError('Le taux maximum est 100%.')
        return value


class AgenceKYCActionSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=['valider', 'refuser', 'demander_document'])
    motif = serializers.CharField(required=False, allow_blank=True)

    def validate(self, attrs):
        if attrs['action'] in ['refuser', 'demander_document'] and not attrs.get('motif'):
            raise serializers.ValidationError({'motif': 'Le motif est obligatoire.'})
        return attrs


class AdminConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdminConfig
        fields = '__all__'
        read_only_fields = ['id', 'updated_at']