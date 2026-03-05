from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('authentification.urls')),
    path('api/agences/', include('agences.urls')),
    path('api/voyages/', include('voyages.urls')),
    path('api/reservations/', include('reservations.urls')),
    path('api/paiements/', include('paiements.urls')),
    path('api/commissions/', include('commissions.urls')),
    path('api/remboursements/', include('remboursements.urls')),
    path('api/notifications/', include('notifications.urls')),
    path('api/tickets/', include('tickets.urls')),
    path('api/litiges/', include('litiges.urls')),
    path('api/administration/', include('administration.urls')),
    path('api/agents/', include('agents.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)