from django.db import transaction
from produits.models import Produit
from stock.services import sortir_stock_fefo, StockInsuffisantError
from .models import Vente, LigneVente


@transaction.atomic
def finaliser_vente(panier, tiers_payant_cnas, numero_assure_cnas, nom_patient, utilisateur=None):
    """
    panier : liste de dicts [{'produit_id': int, 'quantite': int}, ...]
    Crée la Vente, ses LigneVente, décrémente le stock en FEFO, calcule les totaux.
    """
    vente = Vente.objects.create(
        tiers_payant_cnas=tiers_payant_cnas,
        numero_assure_cnas=numero_assure_cnas,
        nom_patient=nom_patient,
        utilisateur=utilisateur,
    )

    for item in panier:
        produit = Produit.objects.get(id=item['produit_id'])
        quantite = item['quantite']

        # Sortie de stock FEFO — lève StockInsuffisantError si pas assez de stock
        sortir_stock_fefo(
            produit, quantite,
            type_mouvement='sortie',
            commentaire=f"Vente #{vente.id}",
            utilisateur=utilisateur,
        )

        LigneVente.objects.create(
            vente=vente,
            produit=produit,
            quantite=quantite,
            prix_unitaire=produit.prix_vente,
            taux_remboursement_applique=produit.taux_remboursement_cnas if tiers_payant_cnas else 0,
        )

    vente.recalculer_totaux()
    return vente