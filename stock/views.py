from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import ReceptionLotForm
from .models import MouvementStock
from django.contrib.auth.decorators import login_required


@login_required
def reception_stock(request):
    if request.method == 'POST':
        form = ReceptionLotForm(request.POST)
        if form.is_valid():
            lot = form.save(commit=False)
            lot.quantite_initiale = lot.quantite
            lot.save()

            MouvementStock.objects.create(
                lot=lot,
                type_mouvement='entree',
                quantite=lot.quantite,
                commentaire=f"Réception initiale - {lot.numero_lot}",
                utilisateur=request.user if request.user.is_authenticated else None,
            )

            messages.success(request, f"Lot {lot.numero_lot} de {lot.quantite} unités enregistré avec succès.")
            return redirect('produits:detail', produit_id=lot.produit.id)
    else:
        form = ReceptionLotForm()

    return render(request, 'stock/reception.html', {'form': form})