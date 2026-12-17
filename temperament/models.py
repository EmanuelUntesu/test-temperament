import uuid

from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from .calcul import TEMPERAMENTS, dominant


class Resultat(models.Model):
    # L'utilisateur est facultatif : on peut passer le test sans compte.
    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="resultats",
        verbose_name=_("utilisateur"),
    )
    # Identifiant non devinable, utilisé dans les URL et pour le partage.
    jeton = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    public = models.BooleanField(_("partagé"), default=False)

    colerique = models.FloatField(_("colérique"))
    sanguin = models.FloatField(_("sanguin"))
    flegmatique = models.FloatField(_("flegmatique"))
    melancolique = models.FloatField(_("mélancolique"))

    # Réponses brutes {"1": true, ...}, utiles si le barème évolue.
    reponses = models.JSONField(default=dict)
    # Temps passé sur le questionnaire, en secondes (mesuré par le navigateur, facultatif)
    duree = models.PositiveIntegerField(_("durée (s)"), null=True, blank=True)
    date = models.DateTimeField(_("date"), auto_now_add=True)

    class Meta:
        ordering = ["-date"]
        verbose_name = _("résultat")
        verbose_name_plural = _("résultats")

    def __str__(self):
        qui = self.utilisateur.username if self.utilisateur else _("anonyme")
        return f"{qui} – {self.date:%d/%m/%Y %H:%M}"

    @property
    def profil(self):
        return {t: getattr(self, t) for t in TEMPERAMENTS}

    @property
    def dominant(self):
        return dominant(self.profil)

    def get_absolute_url(self):
        return reverse("resultat", args=[self.jeton])


class Visite(models.Model):
    """Simple compteur par jour et par page : pas d'IP, pas de cookie, rien de personnel."""

    ACCUEIL = "accueil"
    TEST = "test"
    PAGES = [(ACCUEIL, _("accueil")), (TEST, _("test commencé"))]

    jour = models.DateField(_("jour"))
    page = models.CharField(_("page"), max_length=20, choices=PAGES)
    nombre = models.PositiveIntegerField(_("nombre"), default=0)

    class Meta:
        ordering = ["-jour"]
        constraints = [models.UniqueConstraint(fields=["jour", "page"], name="une_ligne_par_jour_et_page")]
        verbose_name = _("visite")
        verbose_name_plural = _("visites")

    def __str__(self):
        return f"{self.jour:%d/%m/%Y} {self.page} : {self.nombre}"


class Compteur(models.Model):
    """Compteurs anonymes par jour : d'où viennent les visiteurs, langue, appareil,
    étapes atteintes, PDF téléchargés, liens partagés ouverts."""

    SOURCE = "source"
    LANGUE = "langue"
    APPAREIL = "appareil"
    ETAPE = "etape"
    PDF = "pdf"
    PARTAGE = "partage"
    TYPES = [
        (SOURCE, _("source")), (LANGUE, _("langue")), (APPAREIL, _("appareil")),
        (ETAPE, _("étape atteinte")), (PDF, _("PDF téléchargé")), (PARTAGE, _("lien partagé ouvert")),
    ]

    jour = models.DateField(_("jour"))
    type = models.CharField(_("type"), max_length=20, choices=TYPES)
    valeur = models.CharField(_("valeur"), max_length=60, blank=True)
    nombre = models.PositiveIntegerField(_("nombre"), default=0)

    class Meta:
        ordering = ["-jour"]
        constraints = [models.UniqueConstraint(fields=["jour", "type", "valeur"], name="un_compteur_par_jour")]
        verbose_name = _("compteur")
        verbose_name_plural = _("compteurs")

    def __str__(self):
        return f"{self.jour:%d/%m/%Y} {self.type} {self.valeur} : {self.nombre}"
