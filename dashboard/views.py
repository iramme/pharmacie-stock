from django.shortcuts import render
from comptes.decorators import titulaire_requis
from .services import dashboard_context


@titulaire_requis
def accueil(request):
    context = dashboard_context()
    return render(request, 'dashboard/accueil.html', context)