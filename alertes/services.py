from datetime import timedelta
from django.utils import timezone
from produits.models import Produit
from stock.models import Lot


def get_lots_alertes(seuil_jours=90):
    """
    Retourne les lots en stock (quantite > 0) dont la date de péremption
    est dans moins de `seuil_jours` jours, ou déjà dépassée.
    Triés du plus urgent au moins urgent (FEFO).
    """
    date_limite = timezone.now().date() + timedelta(days=seuil_jours)
    return Lot.objects.filter(
        quantite__gt=0,
        date_peremption__lte=date_limite,
    ).select_related('produit', 'emplacement').order_by('date_peremption')


def get_produits_stock_bas():
    """
    Retourne les produits actifs dont le stock total est inférieur ou égal
    à leur seuil stock_min. Calculé en Python car stock_total est une @property.
    """
    produits = Produit.objects.filter(actif=True)
    return [p for p in produits if p.stock_bas]


def compter_alertes():
    """Petit résumé chiffré, utile pour un badge dans la navbar ou le dashboard."""
    lots = get_lots_alertes()
    return {
        'perimes': lots.filter(date_peremption__lt=timezone.now().date()).count(),
        'critiques': lots.filter(
            date_peremption__gte=timezone.now().date(),
            date_peremption__lte=timezone.now().date() + timedelta(days=30),
        ).count(),
        'proches': lots.filter(
            date_peremption__gt=timezone.now().date() + timedelta(days=30),
            date_peremption__lte=timezone.now().date() + timedelta(days=90),
        ).count(),
        'stock_bas': len(get_produits_stock_bas()),
    }