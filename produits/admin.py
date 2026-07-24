from django.contrib import admin
from .models import Categorie, Produit


@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ['nom']
    search_fields = ['nom']


@admin.register(Produit)
class ProduitAdmin(admin.ModelAdmin):
    list_display = [
        'nom_commercial', 'dosage', 'categorie', 'classe',
        'prix_vente', 'stock_total_display', 'stock_bas_display', 'actif',
    ]
    list_filter = ['categorie', 'classe', 'forme', 'actif', 'necessite_chaine_froid']
    search_fields = ['nom_commercial', 'dci', 'code_barre']
    ordering = ['nom_commercial']

    def stock_total_display(self, obj):
        return obj.stock_total
    stock_total_display.short_description = "Stock total"

    def stock_bas_display(self, obj):
        return "⚠️ Bas" if obj.stock_bas else "✅ OK"
    stock_bas_display.short_description = "Statut stock"