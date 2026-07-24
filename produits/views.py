from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from .models import Produit, Categorie
from django.contrib.auth.decorators import login_required
@login_required
def liste_produits(request):
    produits = Produit.objects.filter(actif=True).select_related('categorie')

    recherche = request.GET.get('q', '')
    if recherche:
        produits = produits.filter(
            Q(nom_commercial__icontains=recherche) |
            Q(dci__icontains=recherche) |
            Q(code_barre__icontains=recherche)
        )

    categorie_id = request.GET.get('categorie')
    if categorie_id:
        produits = produits.filter(categorie_id=categorie_id)

    context = {
        'produits': produits,
        'categories': Categorie.objects.all(),
        'recherche': recherche,
        'categorie_selectionnee': categorie_id,
    }
    return render(request, 'produits/liste.html', context)

@login_required
def detail_produit(request, produit_id):
    produit = get_object_or_404(Produit, id=produit_id)
    lots = produit.lots.filter(quantite__gt=0)  # déjà triés par date_peremption (FEFO) via Meta.ordering
    context = {
        'produit': produit,
        'lots': lots,
    }
    return render(request, 'produits/detail.html', context)