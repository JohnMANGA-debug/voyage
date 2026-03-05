from django.urls import path
from . import views

urlpatterns = [
    path('register/client/', views.register_client, name='register-client'),
    path('register/agence/', views.register_agence, name='register-agence'),
    path('verify-email/', views.verify_email, name='verify-email'),
    path('login/', views.login, name='login'),
    path('verify-otp/', views.verify_otp, name='verify-otp'),
    path('forgot-password/', views.forgot_password, name='forgot-password'),
    path('reset-password/', views.reset_password, name='reset-password'),
    path('profile/', views.profile, name='profile'),
    path('profile/update/', views.update_profile, name='update-profile'),
    path('change-password/', views.change_password, name='change-password'),
    path('logout/', views.logout, name='logout'),
]