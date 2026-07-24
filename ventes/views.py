from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from produits.models import Produit
from stock.services import StockInsuffisantError
from .services import finaliser_vente
from .models import Vente
from django.contrib.auth.decorators import login_required

@login_required
def ajouter_au_panier(request, produit_id):
    produit = get_object_or_404(Produit, id=produit_id)
    quantite = int(request.POST.get('quantite', 1))

    panier = request.session.get('panier', [])
    for item in panier:
        if item['produit_id'] == produit.id:
            item['quantite'] += quantite
            break
    else:
        panier.append({'produit_id': produit.id, 'quantite': quantite})

    request.session['panier'] = panier
    messages.success(request, f"{produit} ajouté au panier.")
    return redirect('produits:liste')


@login_required
def voir_panier(request):
    panier = request.session.get('panier', [])
    lignes = []
    total = 0
    for item in panier:
        produit = Produit.objects.get(id=item['produit_id'])
        sous_total = produit.prix_vente * item['quantite']
        total += sous_total
        lignes.append({'produit': produit, 'quantite': item['quantite'], 'sous_total': sous_total})

    return render(request, 'ventes/panier.html', {'lignes': lignes, 'total': total})

@login_required
def retirer_du_panier(request, produit_id):
    panier = request.session.get('panier', [])
    panier = [item for item in panier if item['produit_id'] != produit_id]
    request.session['panier'] = panier
    return redirect('ventes:panier')

@login_required
def valider_vente(request):
    panier = request.session.get('panier', [])
    if not panier:
        messages.error(request, "Le panier est vide.")
        return redirect('ventes:panier')

    if request.method == 'POST':
        tiers_payant = request.POST.get('tiers_payant_cnas') == 'on'
        numero_assure = request.POST.get('numero_assure_cnas', '')
        nom_patient = request.POST.get('nom_patient', '')

        try:
            vente = finaliser_vente(
                panier, tiers_payant, numero_assure, nom_patient,
                utilisateur=request.user if request.user.is_authenticated else None,
            )
        except StockInsuffisantError as e:
            messages.error(request, str(e))
            return redirect('ventes:panier')

        request.session['panier'] = []  # vider le panier
        messages.success(request, f"Vente #{vente.id} enregistrée avec succès.")
        return redirect('ventes:recu', vente_id=vente.id)

    return redirect('ventes:panier')

@login_required
def recu_vente(request, vente_id):
    vente = get_object_or_404(Vente, id=vente_id)
    return render(request, 'ventes/recu.html', {'vente': vente})