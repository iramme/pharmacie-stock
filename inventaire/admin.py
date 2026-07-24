from django.contrib import admin
from .models import SessionInventaire, LigneInventaire


class LigneInventaireInline(admin.TabularInline):
    model = LigneInventaire
    extra = 0
    readonly_fields = ['lot', 'quantite_theorique']


@admin.register(SessionInventaire)
class SessionInventaireAdmin(admin.ModelAdmin):
    list_display = ['nom', 'statut', 'date_debut', 'date_cloture']
    list_filter = ['statut']
    inlines = [LigneInventaireInline]