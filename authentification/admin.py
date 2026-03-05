from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('email', 'nom', 'type', 'statut', 'email_verifie', 'created_at')
    list_filter = ('type', 'statut', 'email_verifie')
    search_fields = ('email', 'nom', 'telephone')
    ordering = ('-created_at',)
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Informations', {'fields': ('nom', 'telephone', 'photo', 'type', 'statut')}),
        ('Vérification', {'fields': ('email_verifie',)}),
        ('Permissions', {'fields': ('is_staff', 'is_superuser', 'groups', 'user_permissions')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'nom', 'telephone', 'type', 'password1', 'password2'),
        }),
    )