from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings

from .models import Agence, AdminConfig
from .serializers import (
    AgenceDetailSerializer, AgenceSettingsSerializer,
    AgenceKYCActionSerializer, AdminConfigSerializer, AgencePublicSerializer
)
from authentification.permissions import IsAgence, IsAdmin, IsAgenceActive


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_agence(request):
    """Profil de l'agence connectée"""
    try:
        agence = request.user.agence
        serializer = AgenceDetailSerializer(agence)
        return Response(serializer.data)
    except Agence.DoesNotExist:
        return Response({'error': 'Agence non trouvée.'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated, IsAgence])
def update_agence_settings(request):
    """Mise à jour des paramètres de l'agence"""
    try:
        agence = request.user.agence
        serializer = AgenceSettingsSerializer(agence, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except Agence.DoesNotExist:
        return Response({'error': 'Agence non trouvée.'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdmin])
def list_agences(request):
    """Liste toutes les agences — Admin uniquement"""
    statut_kyc = request.query_params.get('statut_kyc')
    statut_compte = request.query_params.get('statut_compte')

    agences = Agence.objects.select_related('user').all()
    if statut_kyc:
        agences = agences.filter(statut_kyc=statut_kyc)
    if statut_compte:
        agences = agences.filter(statut_compte=statut_compte)

    serializer = AgenceDetailSerializer(agences, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdmin])
def agence_detail_admin(request, agence_id):
    """Détail d'une agence — Admin"""
    try:
        agence = Agence.objects.select_related('user').get(id=agence_id)
        serializer = AgenceDetailSerializer(agence)
        return Response(serializer.data)
    except Agence.DoesNotExist:
        return Response({'error': 'Agence non trouvée.'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdmin])
def kyc_action(request, agence_id):
    """Valider / Refuser / Demander document — Admin"""
    try:
        agence = Agence.objects.select_related('user').get(id=agence_id)
    except Agence.DoesNotExist:
        return Response({'error': 'Agence non trouvée.'}, status=status.HTTP_404_NOT_FOUND)

    serializer = AgenceKYCActionSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    action = serializer.validated_data['action']
    motif = serializer.validated_data.get('motif', '')

    if action == 'valider':
        agence.statut_kyc = 'VALIDE'
        agence.statut_compte = 'ACTIF'
        agence.validated_at = timezone.now()
        agence.motif_refus = None
        agence.user.statut = 'ACTIF'
        agence.user.save()
        agence.save()
        send_mail(
            subject='Votre dossier a été validé — TransportHub',
            message=f'Bonjour {agence.nom},\n\nVotre dossier KYC a été validé. Vous pouvez maintenant utiliser la plateforme.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[agence.email_pro],
            fail_silently=True,
        )
        return Response({'message': 'Agence validée avec succès.'})

    elif action == 'refuser':
        agence.statut_kyc = 'REFUSE'
        agence.motif_refus = motif
        agence.save()
        send_mail(
            subject='Votre dossier a été refusé — TransportHub',
            message=f'Bonjour {agence.nom},\n\nVotre dossier a été refusé.\nMotif : {motif}\n\nVous pouvez soumettre un nouveau dossier.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[agence.email_pro],
            fail_silently=True,
        )
        return Response({'message': 'Agence refusée.'})

    elif action == 'demander_document':
        send_mail(
            subject='Document supplémentaire requis — TransportHub',
            message=f'Bonjour {agence.nom},\n\nNous avons besoin d\'un document supplémentaire.\nDétails : {motif}',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[agence.email_pro],
            fail_silently=True,
        )
        return Response({'message': 'Demande de document envoyée.'})


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdmin])
def suspendre_agence(request, agence_id):
    try:
        agence = Agence.objects.get(id=agence_id)
        agence.statut_compte = 'SUSPENDU'
        agence.user.statut = 'SUSPENDU'
        agence.user.save()
        agence.save()
        return Response({'message': 'Agence suspendue.'})
    except Agence.DoesNotExist:
        return Response({'error': 'Agence non trouvée.'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdmin])
def reactiver_agence(request, agence_id):
    try:
        agence = Agence.objects.get(id=agence_id)
        agence.statut_compte = 'ACTIF'
        agence.user.statut = 'ACTIF'
        agence.user.save()
        agence.save()
        return Response({'message': 'Agence réactivée.'})
    except Agence.DoesNotExist:
        return Response({'error': 'Agence non trouvée.'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET', 'PUT'])
@permission_classes([IsAuthenticated, IsAdmin])
def admin_config(request):
    config, _ = AdminConfig.objects.get_or_create(id='00000000-0000-0000-0000-000000000001')
    if request.method == 'GET':
        return Response(AdminConfigSerializer(config).data)
    serializer = AdminConfigSerializer(config, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)