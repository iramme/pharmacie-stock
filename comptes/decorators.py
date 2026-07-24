from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import PermissionDenied


def titulaire_requis(view_func):
    def verification(user):
        if not hasattr(user, 'profil') or not user.profil.est_titulaire:
            raise PermissionDenied("Accès réservé au titulaire.")
        return True

    decorated = login_required(user_passes_test(verification)(view_func))
    return decorated