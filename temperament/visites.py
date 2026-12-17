"""Statistiques de fréquentation, sans cookie ni adresse IP : uniquement des compteurs par jour."""
import re
from urllib.parse import urlsplit

from django.db.models import F
from django.utils import timezone

from .models import Compteur, Visite

ROBOTS = re.compile(r"bot|crawl|spider|slurp|preview|curl|wget|python|monitor|facebookexternalhit|whatsapp/", re.I)

# Domaine du référent -> nom lisible
SOURCES = [
    ("whatsapp", "WhatsApp"), ("messenger", "Messenger"), ("facebook", "Facebook"), ("fb.", "Facebook"),
    ("instagram", "Instagram"), ("linkedin", "LinkedIn"), ("lnkd.in", "LinkedIn"),
    ("t.co", "X / Twitter"), ("twitter", "X / Twitter"), ("x.com", "X / Twitter"),
    ("google", "Google"), ("bing", "Bing"), ("duckduckgo", "DuckDuckGo"), ("qwant", "Qwant"),
    ("github", "GitHub"), ("mail", "E-mail"), ("outlook", "E-mail"), ("telegram", "Telegram"),
]


def est_humain(request):
    """Ni robot, ni admin (pour ne pas fausser les chiffres)."""
    if getattr(request, "user", None) and request.user.is_staff:
        return False
    return not ROBOTS.search(request.headers.get("user-agent", ""))


def incrementer(type_, valeur=""):
    ligne, _ = Compteur.objects.get_or_create(jour=timezone.localdate(), type=type_, valeur=valeur[:60])
    Compteur.objects.filter(pk=ligne.pk).update(nombre=F("nombre") + 1)


def source(request):
    """None si on vient d'une autre page du site, sinon le nom de la source."""
    referent = request.headers.get("referer", "")
    if not referent:
        return "Direct"
    hote = (urlsplit(referent).hostname or "").lower()
    if not hote or hote == request.get_host().split(":")[0].lower():
        return None
    for motif, nom in SOURCES:
        if motif in hote:
            return nom
    return hote.removeprefix("www.")


def appareil(request):
    ua = request.headers.get("user-agent", "")
    if re.search(r"ipad|tablet", ua, re.I):
        return "tablette"
    if re.search(r"mobi|android|iphone", ua, re.I):
        return "mobile"
    return "ordinateur"


def compter_arrivee(request):
    """Une arrivée = une visite qui ne vient pas d'une autre page du site."""
    origine = source(request)
    if origine is None:
        return
    incrementer(Compteur.SOURCE, origine)
    incrementer(Compteur.LANGUE, getattr(request, "LANGUAGE_CODE", ""))
    incrementer(Compteur.APPAREIL, appareil(request))


def compter_visite(request, page):
    """+1 pour la page du jour, et les infos d'arrivée si on vient de l'extérieur."""
    if request.method != "GET" or not est_humain(request):
        return
    ligne, _ = Visite.objects.get_or_create(jour=timezone.localdate(), page=page)
    Visite.objects.filter(pk=ligne.pk).update(nombre=F("nombre") + 1)
    compter_arrivee(request)
