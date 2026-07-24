from django.db import transaction, models
from django.utils import timezone
from stock.models import Lot, MouvementStock
from .models import SessionInventaire, LigneInventaire

def ouvrir_session(nom, utilisateur=None):
    """
    Crée une session d'inventaire et génère une LigneInventaire
    pour chaque lot actuellement en stock (quantite > 0).
    """
    session = SessionInventaire.objects.create(nom=nom, utilisateur=utilisateur)

    lots = Lot.objects.filter(quantite__gt=0)
    lignes = [
        LigneInventaire(session=session, lot=lot, quantite_theorique=lot.quantite)
        for lot in lots
    ]
    LigneInventaire.objects.bulk_create(lignes)

    return session


def enregistrer_comptage(ligne, quantite_comptee):
    ligne.quantite_comptee = quantite_comptee
    ligne.date_comptage = timezone.now()
    ligne.save()
    return ligne


@transaction.atomic
def cloturer_session(session, utilisateur=None):
    """
    Applique les écarts constatés : pour chaque ligne comptée dont l'écart
    est différent de zéro, ajuste la quantité réelle du lot et trace
    le mouvement correspondant.
    Les lignes non comptées sont ignorées (considérées comme non vérifiées).
    """
    lignes_avec_ecart = session.lignes.filter(
        quantite_comptee__isnull=False
    ).exclude(quantite_comptee=models.F('quantite_theorique'))

    for ligne in lignes_avec_ecart:
        lot = ligne.lot
        ecart = ligne.ecart

        lot.quantite = ligne.quantite_comptee
        lot.save()

        MouvementStock.objects.create(
            lot=lot,
            type_mouvement='ajustement',
            quantite=ecart,
            commentaire=f"Ajustement inventaire - {session.nom} (écart {ecart:+d})",
            utilisateur=utilisateur,
        )

    session.statut = 'cloture'
    session.date_cloture = timezone.now()
    session.save()

    return session