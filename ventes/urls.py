from django.urls import path
from . import views

app_name = 'ventes'

urlpatterns = [
    path('panier/', views.voir_panier, name='panier'),
    path('panier/ajouter/<int:produit_id>/', views.ajouter_au_panier, name='ajouter'),
    path('panier/retirer/<int:produit_id>/', views.retirer_du_panier, name='retirer'),
    path('panier/valider/', views.valider_vente, name='valider'),
    path('recu/<int:vente_id>/', views.recu_vente, name='recu'),
]