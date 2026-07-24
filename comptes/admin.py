from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin
from .models import Profil


class ProfilInline(admin.StackedInline):
    model = Profil
    can_delete = False


class CustomUserAdmin(UserAdmin):
    inlines = [ProfilInline]


admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)