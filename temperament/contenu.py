"""Textes affichés pour chaque tempérament : description, points forts, conseils."""
from django.utils.translation import gettext_lazy as _

PROFILS = {
    "colerique": {
        "nom": _("Colérique"),
        "titre": _("Le colérique"),
        "couleur": "#e4572e",
        "mots_cles": [_("énergique"), _("déterminé"), _("meneur")],
        "description": _(
            "Le colérique est énergique, impétueux et parfois impulsif. Ses émotions "
            "s'enchaînent vite et il passe facilement de l'enthousiasme à la déception. "
            "Très expressif, il se lit comme un livre ouvert. Dans un groupe, il prend "
            "naturellement les commandes et se donne à fond pour une idée ou une cause."
        ),
        "forces": [
            _("Prend des décisions rapidement"),
            _("Ne lâche pas face aux obstacles"),
            _("Sait mobiliser une équipe autour d'un objectif"),
            _("Organisé et tourné vers les résultats"),
        ],
        "conseils": [
            _("Prendre le temps d'écouter avant de trancher"),
            _("Accepter que les autres avancent à leur rythme"),
            _("Garder un peu d'énergie pour soi : le repos fait partie du travail"),
        ],
    },
    "sanguin": {
        "nom": _("Sanguin"),
        "titre": _("Le sanguin"),
        "couleur": "#f2b134",
        "mots_cles": [_("sociable"), _("optimiste"), _("adaptable")],
        "description": _(
            "Le sanguin est vif, joyeux et optimiste. Il s'adapte à presque toutes les "
            "situations et a souvent besoin de nouveauté. Ses émotions sont intenses mais "
            "passent vite. Il rebondit facilement après un échec et se fait des amis "
            "sans effort."
        ),
        "forces": [
            _("Crée facilement le contact"),
            _("Met de la bonne humeur autour de lui"),
            _("S'adapte vite au changement"),
            _("Rebondit rapidement après un échec"),
        ],
        "conseils": [
            _("Finir un projet avant d'en commencer un autre"),
            _("Noter ses engagements pour ne rien oublier"),
            _("Prendre soin des amitiés de longue date"),
        ],
    },
    "flegmatique": {
        "nom": _("Flegmatique"),
        "titre": _("Le flegmatique"),
        "couleur": "#2a9d8f",
        "mots_cles": [_("calme"), _("patient"), _("fiable")],
        "description": _(
            "Le flegmatique est calme, posé et réfléchi. Sa patience semble sans limite. "
            "Il a une grande capacité de travail, surtout sur la durée, et se montre "
            "tenace et méticuleux. Plutôt réservé, il préfère souvent travailler seul et "
            "met du temps à s'adapter."
        ),
        "forces": [
            _("Reste serein sous la pression"),
            _("Travail régulier et soigné"),
            _("Bon médiateur dans les conflits"),
            _("Fiable sur le long terme"),
        ],
        "conseils": [
            _("Oser donner son avis, même sans y être invité"),
            _("Sortir de temps en temps de sa routine"),
            _("Exprimer ce que l'on ressent plutôt que de tout garder"),
        ],
    },
    "melancolique": {
        "nom": _("Mélancolique"),
        "titre": _("Le mélancolique"),
        "couleur": "#3d6fd1",
        "mots_cles": [_("sensible"), _("profond"), _("exigeant")],
        "description": _(
            "Le mélancolique est sensible et émotif, avec une vie intérieure riche. "
            "Très exigeant envers lui-même, il doute souvent de ses capacités. Il est "
            "plutôt discret et réservé, et l'adaptation sociale lui demande plus "
            "d'efforts qu'aux autres."
        ),
        "forces": [
            _("Sens du détail et du travail bien fait"),
            _("Grande capacité d'analyse"),
            _("Empathie et écoute"),
            _("Fidèle en amitié"),
        ],
        "conseils": [
            _("Être aussi indulgent avec soi qu'avec les autres"),
            _("Célébrer les petites réussites"),
            _("Partager ses inquiétudes au lieu de les ressasser"),
        ],
    },
}
