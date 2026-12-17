from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.http import Http404, HttpResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext as _
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .calcul import TEMPERAMENTS, calculer_profil
from .contenu import PROFILS
from .graphiques import evolution, radar
from .models import Compteur, Resultat, Visite
from .pdf import generer_pdf
from .questions import NB_ETAPES, QUESTIONS, etapes
from .signaux import CLE_SESSION
from .visites import compter_arrivee, compter_visite, est_humain, incrementer


def accueil(request):
    compter_visite(request, Visite.ACCUEIL)
    return render(request, "temperament/accueil.html", {
        "profils": [PROFILS[t] for t in TEMPERAMENTS],
        "nb_questions": len(QUESTIONS),
        "nb_etapes": NB_ETAPES,
    })


def questionnaire(request):
    reponses, manquantes = {}, []

    if request.method == "POST":
        for num in range(1, len(QUESTIONS) + 1):
            valeur = request.POST.get(f"q{num}")
            if valeur in ("oui", "non"):
                reponses[num] = valeur == "oui"
            else:
                manquantes.append(num)

        if not manquantes:
            profil = calculer_profil(reponses)
            resultat = Resultat.objects.create(
                utilisateur=request.user if request.user.is_authenticated else None,
                reponses={str(k): v for k, v in reponses.items()},
                duree=_duree(request),
                **profil,
            )
            if not request.user.is_authenticated:
                # On garde la trace en session pour pouvoir le revoir (et le rattacher plus tard à un compte)
                jetons = request.session.get(CLE_SESSION, [])
                request.session[CLE_SESSION] = jetons + [str(resultat.jeton)]
            return redirect(resultat)
    else:
        compter_visite(request, Visite.TEST)

    return render(request, "temperament/questionnaire.html", {
        "etapes": etapes(),
        "nb_etapes": NB_ETAPES,
        "nb_questions": len(QUESTIONS),
        "reponses": reponses,
        "manquantes": manquantes,
    })


def _duree(request):
    """Durée envoyée par le navigateur, en secondes. Ignorée si absente ou farfelue."""
    try:
        secondes = int(request.POST.get("duree", ""))
    except ValueError:
        return None
    return secondes if 0 < secondes < 24 * 3600 else None


@csrf_exempt
@require_POST
def etape_atteinte(request):
    """Petit signal envoyé par le questionnaire à chaque nouvelle étape (pour voir où l'on abandonne)."""
    try:
        numero = int(request.POST.get("n", ""))
    except ValueError:
        return HttpResponseBadRequest()
    if not 1 <= numero <= NB_ETAPES:
        return HttpResponseBadRequest()
    if est_humain(request):
        incrementer(Compteur.ETAPE, str(numero))
    return HttpResponse(status=204)


def _est_proprietaire(request, resultat):
    if resultat.utilisateur_id:
        return request.user.is_authenticated and resultat.utilisateur_id == request.user.id
    return str(resultat.jeton) in request.session.get(CLE_SESSION, [])


def _resultat_visible(request, jeton):
    resultat = get_object_or_404(Resultat, jeton=jeton)
    proprietaire = _est_proprietaire(request, resultat)
    if not (proprietaire or resultat.public):
        raise Http404
    return resultat, proprietaire


def resultat(request, jeton):
    res, proprietaire = _resultat_visible(request, jeton)
    if not proprietaire and est_humain(request):
        incrementer(Compteur.PARTAGE)
        compter_arrivee(request)
    profil = res.profil
    classement = sorted(TEMPERAMENTS, key=lambda t: profil[t], reverse=True)
    return render(request, "temperament/resultat.html", {
        "resultat": res,
        "proprietaire": proprietaire,
        "dominant": PROFILS[res.dominant],
        "barres": [{"cle": t, "valeur": profil[t], **PROFILS[t]} for t in classement],
        "radar": radar(profil),
        "lien_public": request.build_absolute_uri(res.get_absolute_url()),
    })


@require_POST
def partager(request, jeton):
    res = get_object_or_404(Resultat, jeton=jeton)
    if not _est_proprietaire(request, res):
        raise Http404
    res.public = request.POST.get("public") == "1"
    res.save(update_fields=["public"])
    if res.public:
        messages.success(request, _("Le lien public est actif. Vous pouvez le copier et l'envoyer."))
    else:
        messages.info(request, _("Le résultat n'est plus partagé."))
    return redirect(res)


def pdf(request, jeton):
    res, _proprietaire = _resultat_visible(request, jeton)
    if est_humain(request):
        incrementer(Compteur.PDF)
    reponse = HttpResponse(generer_pdf(res), content_type="application/pdf")
    reponse["Content-Disposition"] = f'attachment; filename="temperament-{res.date:%Y-%m-%d}.pdf"'
    return reponse


@login_required
def historique(request):
    resultats = list(request.user.resultats.all())
    return render(request, "temperament/historique.html", {
        "resultats": [(r, PROFILS[r.dominant]) for r in resultats],
        "evolution": evolution(list(reversed(resultats))),
    })


@login_required
@require_POST
def supprimer(request, jeton):
    res = get_object_or_404(Resultat, jeton=jeton, utilisateur=request.user)
    res.delete()
    messages.info(request, _("Le résultat a été supprimé."))
    return redirect("historique")


def inscription(request):
    suivant = request.POST.get("next") or request.GET.get("next") or ""
    if not url_has_allowed_host_and_scheme(suivant, allowed_hosts={request.get_host()}):
        suivant = ""
    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)  # déclenche aussi le rattachement des tests anonymes
        messages.success(request, _("Bienvenue ! Votre compte est créé."))
        return redirect(suivant or "historique")
    return render(request, "registration/inscription.html", {"form": form, "next": suivant})


def sante(request):
    return HttpResponse("ok", content_type="text/plain")
