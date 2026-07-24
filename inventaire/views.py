from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import SessionInventaire, LigneInventaire
from .services import ouvrir_session, enregistrer_comptage, cloturer_session
from django.contrib.auth.decorators import login_required
@login_required
def liste_sessions(request):
    sessions = SessionInventaire.objects.all()
    return render(request, 'inventaire/liste.html', {'sessions': sessions})

@login_required
def nouvelle_session(request):
    if request.method == 'POST':
        nom = request.POST.get('nom')
        session = ouvrir_session(nom, utilisateur=request.user if request.user.is_authenticated else None)
        messages.success(request, f"Session '{session.nom}' ouverte avec {session.lignes.count()} lots à compter.")
        return redirect('inventaire:detail', session_id=session.id)
    return render(request, 'inventaire/nouvelle.html')

@login_required
def detail_session(request, session_id):
    session = get_object_or_404(SessionInventaire, id=session_id)
    lignes = session.lignes.select_related('lot__produit').all()
    return render(request, 'inventaire/detail.html', {'session': session, 'lignes': lignes})


@login_required
def compter_ligne(request, ligne_id):
    ligne = get_object_or_404(LigneInventaire, id=ligne_id)
    if request.method == 'POST':
        quantite = int(request.POST.get('quantite_comptee'))
        enregistrer_comptage(ligne, quantite)
        messages.success(request, f"Comptage enregistré pour {ligne.lot}.")
    return redirect('inventaire:detail', session_id=ligne.session.id)


@login_required
def cloturer(request, session_id):
    session = get_object_or_404(SessionInventaire, id=session_id)
    if request.method == 'POST':
        cloturer_session(session, utilisateur=request.user if request.user.is_authenticated else None)
        messages.success(request, f"Session '{session.nom}' clôturée. Les écarts ont été appliqués au stock.")
        return redirect('inventaire:liste')
    return redirect('inventaire:detail', session_id=session.id)