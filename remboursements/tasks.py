from celery import shared_task


@shared_task
def traiter_remboursements_annulation_voyage(voyage_id):
    """Traite les remboursements lors de l'annulation d'un voyage"""
    from voyages.models import Voyage
    from reservations.models import Reservation
    try:
        voyage = Voyage.objects.get(id=voyage_id)
        reservations = Reservation.objects.filter(
            voyage=voyage,
            statut__in=['EN_ATTENTE', 'VALIDEE']
        )
        for reservation in reservations:
            traiter_remboursement_unitaire.delay(str(reservation.id), 'ANNULATION_VOYAGE_AGENCE')
        return f'{reservations.count()} remboursements déclenchés'
    except Exception as e:
        return str(e)


@shared_task
def traiter_remboursement_unitaire(reservation_id, motif):
    """Traite un remboursement individuel"""
    from reservations.models import Reservation
    try:
        reservation = Reservation.objects.select_related(
            'paiement', 'client', 'voyage__agence'
        ).get(id=reservation_id)
        # Logique complète implémentée à la phase paiements
        reservation.statut = 'ANNULEE_AGENCE'
        reservation.siege.statut = 'LIBRE'
        reservation.siege.save()
        reservation.save()
        return f'Remboursement traité pour réservation {reservation_id}'
    except Exception as e:
        return str(e)