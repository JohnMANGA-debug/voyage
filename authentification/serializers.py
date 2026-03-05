from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.utils import timezone
from datetime import timedelta
import secrets

User = get_user_model()


class RegisterClientSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['nom', 'email', 'telephone', 'password', 'password_confirm']

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({'password': 'Les mots de passe ne correspondent pas.'})
        return attrs

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError('Cet email est déjà utilisé.')
        return value

    def validate_telephone(self, value):
        if value and User.objects.filter(telephone=value).exists():
            raise serializers.ValidationError('Ce numéro est déjà utilisé.')
        return value

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        token = secrets.token_urlsafe(32)
        user = User.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            nom=validated_data['nom'],
            telephone=validated_data.get('telephone'),
            type='CLIENT',
            statut='INACTIF',
            email_verification_token=token,
            email_verification_expires=timezone.now() + timedelta(hours=1),
        )
        return user


class RegisterAgenceSerializer(serializers.Serializer):
    nom = serializers.CharField(max_length=200)
    email = serializers.EmailField()
    telephone = serializers.CharField(max_length=20)
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)
    numero_wave = serializers.CharField(max_length=20, required=False, allow_blank=True)
    numero_orange_money = serializers.CharField(max_length=20, required=False, allow_blank=True)
    doc_rccm = serializers.FileField(required=False)
    doc_ninea = serializers.FileField(required=False)
    doc_assurance = serializers.FileField(required=False)
    doc_autorisation = serializers.FileField(required=False)

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({'password': 'Les mots de passe ne correspondent pas.'})
        if not attrs.get('numero_wave') and not attrs.get('numero_orange_money'):
            raise serializers.ValidationError('Au moins un numéro Wave ou Orange Money est requis.')
        return attrs

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError('Cet email est déjà utilisé.')
        return value

    def validate_telephone(self, value):
        if User.objects.filter(telephone=value).exists():
            raise serializers.ValidationError('Ce numéro est déjà utilisé.')
        return value

    def create(self, validated_data):
        from agences.models import Agence
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        nom = validated_data.pop('nom')
        email = validated_data.pop('email')
        telephone = validated_data.pop('telephone')

        user = User.objects.create_user(
            email=email,
            password=password,
            nom=nom,
            telephone=telephone,
            type='AGENCE',
            statut='INACTIF',
            email_verifie=True,
        )
        agence = Agence.objects.create(
            user=user,
            nom=nom,
            email_pro=email,
            telephone_pro=telephone,
            numero_wave=validated_data.get('numero_wave', ''),
            numero_orange_money=validated_data.get('numero_orange_money', ''),
            doc_rccm=validated_data.get('doc_rccm'),
            doc_ninea=validated_data.get('doc_ninea'),
            doc_assurance=validated_data.get('doc_assurance'),
            doc_autorisation=validated_data.get('doc_autorisation'),
            statut_kyc='EN_ATTENTE',
        )
        return agence


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(required=False)
    telephone = serializers.CharField(required=False)
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        from django.contrib.auth import authenticate
        email = attrs.get('email')
        telephone = attrs.get('telephone')
        password = attrs.get('password')

        if not email and not telephone:
            raise serializers.ValidationError('Email ou téléphone requis.')

        user = None
        if email:
            user = authenticate(username=email, password=password)
        elif telephone:
            try:
                u = User.objects.get(telephone=telephone)
                user = authenticate(username=u.email, password=password)
            except User.DoesNotExist:
                pass

        if not user:
            raise serializers.ValidationError('Identifiants incorrects.')
        if user.statut == 'SUSPENDU':
            raise serializers.ValidationError('Compte suspendu. Contactez l\'administrateur.')

        attrs['user'] = user
        return attrs


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'nom', 'email', 'telephone', 'type', 'statut',
                  'photo', 'email_verifie', 'created_at']
        read_only_fields = ['id', 'email', 'type', 'statut', 'email_verifie', 'created_at']


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, validators=[validate_password])
    new_password_confirm = serializers.CharField(write_only=True)

    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError({'new_password': 'Les mots de passe ne correspondent pas.'})
        return attrs

    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError('Mot de passe actuel incorrect.')
        return value


class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        if not User.objects.filter(email=value).exists():
            raise serializers.ValidationError('Aucun compte avec cet email.')
        return value


class ResetPasswordSerializer(serializers.Serializer):
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, validators=[validate_password])
    new_password_confirm = serializers.CharField(write_only=True)

    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError({'new_password': 'Les mots de passe ne correspondent pas.'})
        try:
            user = User.objects.get(
                reset_password_token=attrs['token'],
                reset_password_expires__gt=timezone.now()
            )
        except User.DoesNotExist:
            raise serializers.ValidationError({'token': 'Token invalide ou expiré.'})
        attrs['user'] = user
        return attrs


class OTPVerifySerializer(serializers.Serializer):
    otp = serializers.CharField(max_length=6)
    temp_token = serializers.CharField()