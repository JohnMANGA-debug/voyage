from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.db.models import Q
from django.utils import timezone

from .models import Voyage, Vehicule, Siege
from .serializers import (
    VoyageListSerializer, VoyageDetailSerializer, VoyageCreateSerializer,
    VehiculeSerializer
)
from authentification.permissions import IsAgence, IsAgenceActive, IsAdmin


# ═══════════════════════════════════════════
# VÉHICULES
# ═══════════════════════════════════════════

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAgence])
def mes_vehicules(request):
    agence = request.user.agence
    vehicules = Vehicule.objects.filter(agence=agence).prefetch_related('photos')
    serializer = VehiculeSerializer(vehicules, many=True)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAgence, IsAgenceActive])
def creer_vehicule(request):
    agence = request.user.agence
    if agence.statut_compte == 'BLOQUE':
        return Response({'error': 'Compte bloqué. Réglez vos commissions.'}, status=status.HTTP_403_FORBIDDEN)
    serializer = VehiculeSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(agence=agence)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated, IsAgence])
def vehicule_detail(request, vehicule_id):
    try:
        vehicule = Vehicule.objects.get(id=vehicule_id, agence=request.user.agence)
    except Vehicule.DoesNotExist:
        return Response({'error': 'Véhicule non trouvé.'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        return Response(VehiculeSerializer(vehicule).data)

    if request.method == 'PUT':
        serializer = VehiculeSerializer(vehicule, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    if request.method == 'DELETE':
        if vehicule.voyages.filter(statut__in=['OUVERT', 'PRESQUE_COMPLET']).exists():
            return Response({'error': 'Véhicule assigné à des voyages actifs.'}, status=status.HTTP_400_BAD_REQUEST)
        vehicule.statut = 'SUSPENDU'
        vehicule.save()
        return Response({'message': 'Véhicule suspendu.'})


# ═══════════════════════════════════════════
# VOYAGES — PUBLIC
# ═══════════════════════════════════════════

@api_view(['GET'])
@permission_classes([AllowAny])
def rechercher_voyages(request):
    """Recherche publique de voyages"""
    ville_depart = request.query_params.get('depart', '')
    ville_arrivee = request.query_params.get('arrivee', '')
    date = request.query_params.get('date')
    prix_min = request.query_params.get('prix_min')
    prix_max = request.query_params.get('prix_max')
    type_bus = request.query_params.get('type_bus')
    agence_nom = request.query_params.get('agence')
    tri = request.query_params.get('tri', 'heure_depart')

    voyages = Voyage.objects.filter(
        statut__in=['OUVERT', 'PRESQUE_COMPLET'],
        agence__statut_kyc='VALIDE',
    ).select_related('agence', 'bus')

    if ville_depart:
        voyages = voyages.filter(ville_depart__icontains=ville_depart)
    if ville_arrivee:
        voyages = voyages.filter(ville_arrivee__icontains=ville_arrivee)
    if date:
        voyages = voyages.filter(date=date)
    if prix_min:
        voyages = voyages.filter(prix__gte=prix_min)
    if prix_max:
        voyages = voyages.filter(prix__lte=prix_max)
    if type_bus:
        voyages = voyages.filter(bus__type=type_bus)
    if agence_nom:
        voyages = voyages.filter(agence__nom__icontains=agence_nom)

    tri_options = {
        'prix_asc': 'prix',
        'prix_desc': '-prix',
        'heure_depart': 'heure_depart',
        'popularite': '-sieges_vendus',
    }
    voyages = voyages.order_by(tri_options.get(tri, 'heure_depart'))

    serializer = VoyageListSerializer(voyages, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([AllowAny])
def voyage_detail_public(request, voyage_id):
    try:
        voyage = Voyage.objects.select_related('agence', 'bus').prefetch_related('sieges').get(
            id=voyage_id,
            statut__in=['OUVERT', 'PRESQUE_COMPLET', 'COMPLET']
        )
        serializer = VoyageDetailSerializer(voyage)
        return Response(serializer.data)
    except Voyage.DoesNotExist:
        return Response({'error': 'Voyage non trouvé.'}, status=status.HTTP_404_NOT_FOUND)


# ═══════════════════════════════════════════
# VOYAGES — AGENCE
# ═══════════════════════════════════════════

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAgence])
def mes_voyages(request):
    agence = request.user.agence
    voyages = Voyage.objects.filter(agence=agence).select_related('bus').order_by('-date', '-heure_depart')
    serializer = VoyageListSerializer(voyages, many=True)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAgence, IsAgenceActive])
def creer_voyage(request):
    agence = request.user.agence
    if agence.statut_compte == 'BLOQUE':
        return Response({'error': 'Compte bloqué. Réglez vos commissions.'}, status=status.HTTP_403_FORBIDDEN)
    serializer = VoyageCreateSerializer(data=request.data, context={'request': request})
    if serializer.is_valid():
        voyage = serializer.save()
        return Response(VoyageDetailSerializer(voyage).data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated, IsAgence])
def voyage_detail_agence(request, voyage_id):
    try:
        voyage = Voyage.objects.get(id=voyage_id, agence=request.user.agence)
    except Voyage.DoesNotExist:
        return Response({'error': 'Voyage non trouvé.'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        return Response(VoyageDetailSerializer(voyage).data)

    if request.method == 'PUT':
        agence = request.user.agence
        if agence.statut_compte == 'BLOQUE':
            return Response({'error': 'Compte bloqué.'}, status=status.HTTP_403_FORBIDDEN)
        ancienne_heure = voyage.heure_depart
        serializer = VoyageCreateSerializer(voyage, data=request.data, partial=True, context={'request': request})
        if serializer.is_valid():
            voyage_maj = serializer.save()
            # Notifier clients si horaire modifié
            if 'heure_depart' in request.data and str(ancienne_heure) != str(voyage_maj.heure_depart):
                _notifier_clients_modification(voyage_maj)
            return Response(VoyageDetailSerializer(voyage_maj).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    if request.method == 'DELETE':
        return annuler_voyage_action(request, voyage)


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAgence])
def annuler_voyage(request, voyage_id):
    try:
        voyage = Voyage.objects.get(id=voyage_id, agence=request.user.agence)
        return annuler_voyage_action(request, voyage)
    except Voyage.DoesNotExist:
        return Response({'error': 'Voyage non trouvé.'}, status=status.HTTP_404_NOT_FOUND)


def annuler_voyage_action(request, voyage):
    if voyage.statut == 'ANNULE':
        return Response({'error': 'Voyage déjà annulé.'}, status=status.HTTP_400_BAD_REQUEST)
    voyage.statut = 'ANNULE'
    voyage.save()
    # Déclencher remboursements automatiques
    from remboursements.tasks import traiter_remboursements_annulation_voyage
    traiter_remboursements_annulation_voyage.delay(str(voyage.id))
    return Response({'message': 'Voyage annulé. Remboursements en cours de traitement.'})


def _notifier_clients_modification(voyage):
    from notifications.models import Notification
    reservations = voyage.reservations.filter(statut__in=['EN_ATTENTE', 'VALIDEE'])
    for res in reservations:
        Notification.objects.create(
            destinataire=res.client,
            type_destinataire='CLIENT',
            titre='Modification d\'horaire',
            message=f'L\'horaire du voyage {voyage.ville_depart} → {voyage.ville_arrivee} du {voyage.date} a été modifié. Nouveau départ : {voyage.heure_depart}.',
            lien=f'/client/tickets/{res.id}'
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdmin])
def tous_les_voyages(request):
    voyages = Voyage.objects.all().select_related('agence', 'bus').order_by('-date')
    serializer = VoyageListSerializer(voyages, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def simulateur_commission(request):
    """Calcul temps réel de la commission"""
    prix = request.query_params.get('prix', 0)
    try:
        prix = float(prix)
        rate = getattr(settings, 'COMMISSION_RATE', 0.05)
        commission = round(prix * rate, 2)
        total = round(prix + commission, 2)
        prix_conseille = round(prix / (1 - rate), 2)
        return Response({
            'prix_billet': prix,
            'commission': commission,
            'taux': rate * 100,
            'total_client': total,
            'prix_conseille': prix_conseille,
        })
    except (ValueError, TypeError):
        return Response({'error': 'Prix invalide.'}, status=status.HTTP_400_BAD_REQUEST)