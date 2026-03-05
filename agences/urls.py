from django.urls import path
from . import views

urlpatterns = [
    path('my/', views.my_agence, name='my-agence'),
    path('settings/', views.update_agence_settings, name='agence-settings'),
    path('list/', views.list_agences, name='list-agences'),
    path('<uuid:agence_id>/', views.agence_detail_admin, name='agence-detail'),
    path('<uuid:agence_id>/kyc/', views.kyc_action, name='kyc-action'),
    path('<uuid:agence_id>/suspendre/', views.suspendre_agence, name='suspendre-agence'),
    path('<uuid:agence_id>/reactiver/', views.reactiver_agence, name='reactiver-agence'),
    path('config/admin/', views.admin_config, name='admin-config'),
]