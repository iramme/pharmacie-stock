from django.contrib import admin
from .models import Vente, LigneVente


class LigneVenteInline(admin.TabularInline):
    model = LigneVente
    extra = 0
    readonly_fields = ['produit', 'quantite', 'prix_unitaire', 'taux_remboursement_applique']


@admin.register(Vente)
class VenteAdmin(admin.ModelAdmin):
    list_display = ['id', 'date_vente', 'tiers_payant_cnas', 'montant_total', 'montant_a_charge_patient']
    list_filter = ['tiers_payant_cnas', 'date_vente']
    inlines = [LigneVenteInline]