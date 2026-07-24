from django.db import transaction
from .models import Lot, MouvementStock


class StockInsuffisantError(Exception):
    """Levée quand il n'y a pas assez de stock disponible pour un produit."""
    pass


@transaction.atomic
def sortir_stock_fefo(produit, quantite_demandee, type_mouvement='sortie', commentaire='', utilisateur=None):
    """
    Retire `quantite_demandee` unités du stock d'un produit en respectant FEFO :
    on puise d'abord dans les lots dont la date de péremption est la plus proche.

    Retourne la liste des mouvements créés.
    Lève StockInsuffisantError si le stock total est insuffisant.
    """
    lots_disponibles = Lot.objects.filter(
        produit=produit, quantite__gt=0
    ).order_by('date_peremption')  # FEFO explicite, même si déjà le tri par défaut

    stock_disponible = sum(lot.quantite for lot in lots_disponibles)
    if stock_disponible < quantite_demandee:
        raise StockInsuffisantError(
            f"Stock insuffisant pour {produit.nom_commercial} : "
            f"demandé {quantite_demandee}, disponible {stock_disponible}"
        )

    quantite_restante = quantite_demandee
    mouvements_crees = []

    for lot in lots_disponibles:
        if quantite_restante <= 0:
            break

        quantite_prise = min(lot.quantite, quantite_restante)
        lot.quantite -= quantite_prise
        lot.save()

        mouvement = MouvementStock.objects.create(
            lot=lot,
            type_mouvement=type_mouvement,
            quantite=-quantite_prise,
            commentaire=commentaire,
            utilisateur=utilisateur,
        )
        mouvements_crees.append(mouvement)
        quantite_restante -= quantite_prise

    return mouvements_crees