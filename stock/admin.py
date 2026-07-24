from django.contrib import admin
from django.utils.html import format_html
from .models import Emplacement, Lot, MouvementStock


@admin.register(Emplacement)
class EmplacementAdmin(admin.ModelAdmin):
    list_display = ['nom', 'type_emplacement']
    list_filter = ['type_emplacement']


@admin.register(Lot)
class LotAdmin(admin.ModelAdmin):
    list_display = [
        'produit', 'numero_lot', 'fournisseur', 'emplacement',
        'quantite', 'date_peremption', 'statut_peremption_display',
    ]
    list_filter = ['emplacement', 'fournisseur']
    search_fields = ['produit__nom_commercial', 'numero_lot']
    ordering = ['date_peremption']  # FEFO visible directement dans l'admin
    date_hierarchy = 'date_peremption'

    COULEURS = {
        'perime': '#dc3545',     # rouge
        'critique': '#fd7e14',   # orange
        'proche': '#ffc107',     # jaune
        'ok': '#198754',         # vert
    }
    LABELS = {
        'perime': 'Périmé',
        'critique': 'Critique (< 30j)',
        'proche': 'Proche (< 90j)',
        'ok': 'OK',
    }

    def statut_peremption_display(self, obj):
        statut = obj.statut_peremption
        return format_html(
            '<span style="color: white; background-color: {}; padding: 3px 8px; border-radius: 4px;">{}</span>',
            self.COULEURS[statut], self.LABELS[statut]
        )
    statut_peremption_display.short_description = "Statut péremption"


@admin.register(MouvementStock)
class MouvementStockAdmin(admin.ModelAdmin):
    list_display = ['lot', 'type_mouvement', 'quantite', 'date_mouvement', 'utilisateur']
    list_filter = ['type_mouvement', 'date_mouvement']
    search_fields = ['lot__produit__nom_commercial', 'lot__numero_lot']
    ordering = ['-date_mouvement']
    readonly_fields = ['date_mouvement']