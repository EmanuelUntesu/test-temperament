from datetime import timedelta

from django.conf import settings
from django.contrib import admin
from django.contrib.auth.models import User
from django.db.models import Avg, Count, Sum
from django.db.models.functions import TruncMonth
from django.template.response import TemplateResponse
from django.urls import path
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from .calcul import TEMPERAMENTS
from .contenu import PROFILS
from .graphiques import barres, courbes_jours
from .models import Compteur, Resultat, Visite
from .questions import NB_ETAPES


@admin.register(Resultat)
class ResultatAdmin(admin.ModelAdmin):
    list_display = ("date", "utilisateur", "dominant_affiche", "public")
    list_filter = ("public", "date")
    search_fields = ("utilisateur__username",)
    readonly_fields = ("jeton", "date", "reponses")
    change_list_template = "admin/temperament/resultat/change_list.html"

    @admin.display(description=_("dominant"))
    def dominant_affiche(self, obj):
        return PROFILS[obj.dominant]["nom"]

    def get_urls(self):
        urls = [
            path("statistiques/", self.admin_site.admin_view(self.statistiques), name="temperament_statistiques"),
        ]
        return urls + super().get_urls()

    def statistiques(self, request):
        """Chiffres agrégés uniquement : aucune donnée personnelle n'apparaît ici."""
        qs = Resultat.objects.all()
        total = qs.count()
        aujourdhui = timezone.localdate()
        depuis_30j = aujourdhui - timedelta(days=29)

        # --- Profils ---
        moyennes = qs.aggregate(**{t: Avg(t) for t in TEMPERAMENTS})
        repartition = dict.fromkeys(TEMPERAMENTS, 0)
        for r in qs.only(*TEMPERAMENTS):
            repartition[r.dominant] += 1
        lignes = [{
            "nom": PROFILS[t]["nom"],
            "couleur": PROFILS[t]["couleur"],
            "moyenne": moyennes[t] or 0,
            "dominants": repartition[t],
            "part": (repartition[t] / total * 100) if total else 0,
        } for t in TEMPERAMENTS]

        # --- Visites ---
        def somme_visites(page, **filtre):
            return Visite.objects.filter(page=page, **filtre).aggregate(n=Sum("nombre"))["n"] or 0

        def compteurs(type_, **filtre):
            lignes = Compteur.objects.filter(type=type_, **filtre).values("valeur").annotate(n=Sum("nombre"))
            return {l["valeur"]: l["n"] for l in lignes}

        def total_compteur(type_):
            return sum(compteurs(type_).values())

        commences = somme_visites(Visite.TEST)
        # Taux de complétion : seulement les tests finis depuis qu'on compte les visites
        debut = Visite.objects.filter(page=Visite.TEST).order_by("jour").values_list("jour", flat=True).first()
        termines_depuis = qs.filter(date__date__gte=debut).count() if debut else 0

        # --- Courbes des 30 derniers jours ---
        jours = [depuis_30j + timedelta(days=i) for i in range(30)]
        par_jour = {(v.jour, v.page): v.nombre for v in Visite.objects.filter(jour__gte=depuis_30j)}
        finis = dict.fromkeys(jours, 0)
        for d in qs.filter(date__date__gte=depuis_30j).values_list("date", flat=True):
            jour = timezone.localtime(d).date()
            if jour in finis:
                finis[jour] += 1
        courbes = courbes_jours(jours, [
            (_("Visites de l'accueil"), "#5b4bdb", [par_jour.get((j, Visite.ACCUEIL), 0) for j in jours]),
            (_("Tests commencés"), "#f2b134", [par_jour.get((j, Visite.TEST), 0) for j in jours]),
            (_("Tests terminés"), "#2a9d8f", [finis[j] for j in jours]),
        ])

        # --- Entonnoir : étape atteinte -> terminé ---
        etapes = compteurs(Compteur.ETAPE)
        premier_jour_etapes = Compteur.objects.filter(type=Compteur.ETAPE).order_by("jour").values_list("jour", flat=True).first()
        termines_etapes = qs.filter(date__date__gte=premier_jour_etapes).count() if premier_jour_etapes else 0
        base = etapes.get("1", 0)
        entonnoir = [(_("Étape %(n)s") % {"n": n}, etapes.get(str(n), 0)) for n in range(1, NB_ETAPES + 1)]
        entonnoir.append((_("Terminé"), termines_etapes))
        entonnoir = [{
            "nom": nom, "n": n,
            "part": min(n / base * 100, 100) if base else 0,
        } for nom, n in entonnoir]

        # --- Sources, langues, appareils ---
        noms_langues = dict(settings.LANGUAGES)
        noms_appareils = {"mobile": _("Mobile"), "ordinateur": _("Ordinateur"), "tablette": _("Tablette")}

        def trie(dico, noms=None):
            return [((noms or {}).get(k, k) or "?", n) for k, n in dico.items()]

        sources = sorted(compteurs(Compteur.SOURCE).items(), key=lambda x: -x[1])
        sources = [(_("Direct") if k == "Direct" else k, n) for k, n in sources]
        langues = sorted(trie(compteurs(Compteur.LANGUE), noms_langues), key=lambda x: -x[1])
        appareils = sorted(trie(compteurs(Compteur.APPAREIL), noms_appareils), key=lambda x: -x[1])

        # --- Durée du test ---
        durees = sorted(qs.filter(duree__isnull=False, duree__lte=2 * 3600).values_list("duree", flat=True))
        tranches = [(0, 5), (5, 10), (10, 15), (15, 20), (20, 30), (30, 120)]
        histogramme = [
            (_("plus de 30 min") if a == 30 else f"{a}–{b} min", sum(1 for s in durees if a * 60 <= s < b * 60))
            for a, b in tranches
        ]

        # --- Comptes ---
        membres = User.objects.filter(is_staff=False)
        avec_compte = qs.filter(utilisateur__isnull=False)
        revenus = avec_compte.values("utilisateur").annotate(n=Count("id")).filter(n__gte=2).count()

        # --- Tests par mois ---
        par_mois = list(
            qs.annotate(mois=TruncMonth("date")).values("mois").annotate(n=Count("id")).order_by("-mois")[:12]
        )
        maxi = max((m["n"] for m in par_mois), default=0)
        visites_mois = {}
        for v in Visite.objects.annotate(mois=TruncMonth("jour")).values("mois", "page").annotate(n=Sum("nombre")):
            visites_mois.setdefault((v["mois"].year, v["mois"].month), {})[v["page"]] = v["n"]
        for m in par_mois:
            m["largeur"] = m["n"] / maxi * 100 if maxi else 0
            compteurs_mois = visites_mois.get((m["mois"].year, m["mois"].month), {})
            m["visites"] = compteurs_mois.get(Visite.ACCUEIL, 0)
            m["commences"] = compteurs_mois.get(Visite.TEST, 0)

        contexte = {
            **self.admin_site.each_context(request),
            "title": _("Statistiques anonymes"),
            "opts": self.model._meta,
            "total": total,
            "anonymes": qs.filter(utilisateur__isnull=True).count(),
            "derniers_30j": qs.filter(date__gte=timezone.now() - timedelta(days=30)).count(),
            "partages": qs.filter(public=True).count(),
            "lignes": lignes,
            "par_mois": par_mois,
            "visites": somme_visites(Visite.ACCUEIL),
            "visites_30j": somme_visites(Visite.ACCUEIL, jour__gte=depuis_30j),
            "commences": commences,
            "commences_30j": somme_visites(Visite.TEST, jour__gte=depuis_30j),
            "taux": min(termines_depuis / commences * 100, 100) if commences else None,
            "pdf": total_compteur(Compteur.PDF),
            "liens_ouverts": total_compteur(Compteur.PARTAGE),
            "courbes": courbes,
            "entonnoir": entonnoir,
            "sources": barres(sources, "#5b4bdb"),
            "langues": barres(langues, "#e4572e"),
            "appareils": barres(appareils, "#2a9d8f"),
            "durees": barres(histogramme, "#f2b134"),
            "duree_mediane": durees[len(durees) // 2] / 60 if durees else None,
            "nb_durees": len(durees),
            "membres": membres.count(),
            "membres_30j": membres.filter(date_joined__date__gte=depuis_30j).count(),
            "revenus": revenus,
            "part_avec_compte": avec_compte.count() / total * 100 if total else 0,
            "tests_par_membre": avec_compte.count() / membres.count() if membres.exists() else 0,
        }
        return TemplateResponse(request, "admin/temperament/statistiques.html", contexte)


admin.site.site_header = _("Test de tempérament – administration")
admin.site.site_title = _("Administration")
