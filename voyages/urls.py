from django.urls import path
from . import views

urlpatterns = [
    # Public
    path('rechercher/', views.rechercher_voyages, name='rechercher-voyages'),
    path('<uuid:voyage_id>/public/', views.voyage_detail_public, name='voyage-detail-public'),
    path('simulateur/', views.simulateur_commission, name='simulateur-commission'),

    # Agence — Véhicules
    path('vehicules/', views.mes_vehicules, name='mes-vehicules'),
    path('vehicules/creer/', views.creer_vehicule, name='creer-vehicule'),
    path('vehicules/<uuid:vehicule_id>/', views.vehicule_detail, name='vehicule-detail'),

    # Agence — Voyages
    path('mes-voyages/', views.mes_voyages, name='mes-voyages'),
    path('creer/', views.creer_voyage, name='creer-voyage'),
    path('<uuid:voyage_id>/', views.voyage_detail_agence, name='voyage-detail-agence'),
    path('<uuid:voyage_id>/annuler/', views.annuler_voyage, name='annuler-voyage'),

    # Admin
    path('admin/tous/', views.tous_les_voyages, name='tous-voyages'),
]