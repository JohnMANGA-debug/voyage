from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from datetime import timedelta
import secrets
import random

from .serializers import (
    RegisterClientSerializer, RegisterAgenceSerializer,
    LoginSerializer, UserProfileSerializer, ChangePasswordSerializer,
    ForgotPasswordSerializer, ResetPasswordSerializer, OTPVerifySerializer
)
from authentification.models import User


def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }


def send_verification_email(user):
    verification_url = f"{settings.FRONTEND_URL}/auth/verify-email?token={user.email_verification_token}"
    send_mail(
        subject='Vérification de votre email — TransportHub',
        message=f'Bonjour {user.nom},\n\nCliquez sur ce lien pour vérifier votre email :\n{verification_url}\n\nLien valable 1 heure.',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=True,
    )


def send_reset_email(user):
    reset_url = f"{settings.FRONTEND_URL}/auth/reset-password?token={user.reset_password_token}"
    send_mail(
        subject='Réinitialisation de mot de passe — TransportHub',
        message=f'Bonjour {user.nom},\n\nCliquez sur ce lien pour réinitialiser votre mot de passe :\n{reset_url}\n\nLien valable 1 heure.',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=True,
    )


@api_view(['POST'])
@permission_classes([AllowAny])
def register_client(request):
    serializer = RegisterClientSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        send_verification_email(user)
        return Response({
            'message': 'Compte créé. Vérifiez votre email pour activer votre compte.',
            'email': user.email
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def register_agence(request):
    serializer = RegisterAgenceSerializer(data=request.data)
    if serializer.is_valid():
        agence = serializer.save()
        # Notifier l'admin
        try:
            admin = User.objects.filter(type='ADMIN').first()
            if admin:
                from notifications.models import Notification
                Notification.objects.create(
                    destinataire=admin,
                    type_destinataire='ADMIN',
                    titre='Nouvelle demande KYC',
                    message=f'L\'agence "{agence.nom}" a soumis son dossier KYC.',
                    lien='/admin/kyc-review'
                )
        except Exception:
            pass
        return Response({
            'message': 'Dossier soumis. Votre compte sera activé après validation de votre dossier KYC.',
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def verify_email(request):
    token = request.data.get('token')
    if not token:
        return Response({'error': 'Token manquant.'}, status=status.HTTP_400_BAD_REQUEST)
    try:
        user = User.objects.get(
            email_verification_token=token,
            email_verification_expires__gt=timezone.now()
        )
        user.email_verifie = True
        user.statut = 'ACTIF'
        user.email_verification_token = None
        user.email_verification_expires = None
        user.save()
        tokens = get_tokens_for_user(user)
        return Response({
            'message': 'Email vérifié. Compte activé.',
            'tokens': tokens,
            'user': UserProfileSerializer(user).data
        })
    except User.DoesNotExist:
        return Response({'error': 'Token invalide ou expiré.'}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.validated_data['user']

        # 2FA pour admin
        if user.type == 'ADMIN':
            otp = str(random.randint(100000, 999999))
            user.otp_secret = otp
            user.save()
            send_mail(
                subject='Code OTP — TransportHub Admin',
                message=f'Votre code OTP : {otp}\nValable 10 minutes.',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=True,
            )
            temp_token = secrets.token_urlsafe(32)
            # Stocker temporairement dans otp_secret avec le temp_token
            user.otp_secret = f"{otp}:{temp_token}"
            user.save()
            return Response({
                'require_2fa': True,
                'temp_token': temp_token,
                'message': 'Code OTP envoyé sur votre email.'
            })

        tokens = get_tokens_for_user(user)
        return Response({
            'tokens': tokens,
            'user': UserProfileSerializer(user).data
        })
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def verify_otp(request):
    serializer = OTPVerifySerializer(data=request.data)
    if serializer.is_valid():
        otp = serializer.validated_data['otp']
        temp_token = serializer.validated_data['temp_token']
        try:
            user = User.objects.get(type='ADMIN')
            stored = user.otp_secret or ''
            parts = stored.split(':')
            if len(parts) == 2 and parts[0] == otp and parts[1] == temp_token:
                user.otp_secret = None
                user.save()
                tokens = get_tokens_for_user(user)
                return Response({
                    'tokens': tokens,
                    'user': UserProfileSerializer(user).data
                })
            return Response({'error': 'Code OTP invalide.'}, status=status.HTTP_400_BAD_REQUEST)
        except User.DoesNotExist:
            return Response({'error': 'Erreur.'}, status=status.HTTP_400_BAD_REQUEST)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def forgot_password(request):
    serializer = ForgotPasswordSerializer(data=request.data)
    if serializer.is_valid():
        user = User.objects.get(email=serializer.validated_data['email'])
        token = secrets.token_urlsafe(32)
        user.reset_password_token = token
        user.reset_password_expires = timezone.now() + timedelta(hours=1)
        user.save()
        send_reset_email(user)
        return Response({'message': 'Lien de réinitialisation envoyé sur votre email.'})
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def reset_password(request):
    serializer = ResetPasswordSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.validated_data['user']
        user.set_password(serializer.validated_data['new_password'])
        user.reset_password_token = None
        user.reset_password_expires = None
        user.save()
        return Response({'message': 'Mot de passe réinitialisé avec succès.'})
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def profile(request):
    serializer = UserProfileSerializer(request.user)
    return Response(serializer.data)


@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def update_profile(request):
    serializer = UserProfileSerializer(request.user, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def change_password(request):
    serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
    if serializer.is_valid():
        request.user.set_password(serializer.validated_data['new_password'])
        request.user.save()
        return Response({'message': 'Mot de passe modifié avec succès.'})
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    try:
        refresh_token = request.data.get('refresh')
        token = RefreshToken(refresh_token)
        token.blacklist()
        return Response({'message': 'Déconnexion réussie.'})
    except TokenError:
        return Response({'error': 'Token invalide.'}, status=status.HTTP_400_BAD_REQUEST)