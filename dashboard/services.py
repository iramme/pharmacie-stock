from datetime import timedelta
from django.utils import timezone
from django.db.models import Sum, F
from produits.models import Produit
from stock.models import Lot, MouvementStock
from ventes.models import Vente, LigneVente
from alertes.services import compter_alertes


def valeur_totale_stock():
    """Valeur du stock au prix d'achat, somme sur tous les lots actifs."""
    lots = Lot.objects.filter(quantite__gt=0)
    total = sum(lot.quantite * lot.prix_achat_unitaire for lot in lots)
    return total


def stats_ventes_du_jour():
    aujourdhui = timezone.now().date()
    ventes = Vente.objects.filter(date_vente__date=aujourdhui)
    return {
        'nombre_ventes': ventes.count(),
        'montant_total': ventes.aggregate(total=Sum('montant_total'))['total'] or 0,
        'montant_rembourse_cnas': ventes.aggregate(total=Sum('montant_rembourse_cnas'))['total'] or 0,
    }


def stats_ventes_periode(jours=30):
    date_debut = timezone.now() - timedelta(days=jours)
    ventes = Vente.objects.filter(date_vente__gte=date_debut)
    return {
        'nombre_ventes': ventes.count(),
        'montant_total': ventes.aggregate(total=Sum('montant_total'))['total'] or 0,
    }


def produits_les_plus_vendus(jours=30, top=5):
    """Classement des produits par quantité vendue sur la période."""
    date_debut = timezone.now() - timedelta(days=jours)
    return (
        LigneVente.objects
        .filter(vente__date_vente__gte=date_debut)
        .values('produit__nom_commercial')
        .annotate(quantite_totale=Sum('quantite'))
        .order_by('-quantite_totale')[:top]
    )


def produits_dormants(jours=90, top=5):
    """
    Produits en stock (stock_total > 0) qui n'ont eu aucune sortie
    depuis `jours` jours — utile pour repérer le surstockage.
    """
    date_limite = timezone.now() - timedelta(days=jours)
    produits_vendus_recemment = set(
        LigneVente.objects
        .filter(vente__date_vente__gte=date_limite)
        .values_list('produit_id', flat=True)
        .distinct()
    )
    candidats = Produit.objects.filter(actif=True)
    dormants = [
        p for p in candidats
        if p.id not in produits_vendus_recemment and p.stock_total > 0
    ]
    return dormants[:top]


def dashboard_context():
    return {
        'valeur_stock': valeur_totale_stock(),
        'ventes_jour': stats_ventes_du_jour(),
        'ventes_30j': stats_ventes_periode(30),
        'alertes': compter_alertes(),
        'top_ventes': produits_les_plus_vendus(),
        'produits_dormants': produits_dormants(),
    }