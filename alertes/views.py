from django.shortcuts import render
from .services import get_lots_alertes, get_produits_stock_bas, compter_alertes
from django.contrib.auth.decorators import login_required

@login_required
def liste_alertes(request):
    context = {
        'lots_peremption': get_lots_alertes(),
        'produits_stock_bas': get_produits_stock_bas(),
        'compteurs': compter_alertes(),
    }
    return render(request, 'alertes/liste.html', context)