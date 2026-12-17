"""À la connexion, on rattache au compte les tests passés en anonyme."""
from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver

from .models import Resultat

CLE_SESSION = "resultats_anonymes"


@receiver(user_logged_in)
def rattacher_resultats(sender, request, user, **kwargs):
    jetons = request.session.pop(CLE_SESSION, [])
    if jetons:
        Resultat.objects.filter(jeton__in=jetons, utilisateur__isnull=True).update(utilisateur=user)
