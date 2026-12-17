from django.urls import path

from . import views

urlpatterns = [
    path("", views.accueil, name="accueil"),
    path("test/", views.questionnaire, name="questionnaire"),
    path("resultat/<uuid:jeton>/", views.resultat, name="resultat"),
    path("resultat/<uuid:jeton>/partager/", views.partager, name="partager"),
    path("resultat/<uuid:jeton>/pdf/", views.pdf, name="pdf"),
    path("resultat/<uuid:jeton>/supprimer/", views.supprimer, name="supprimer"),
    path("historique/", views.historique, name="historique"),
    path("comptes/inscription/", views.inscription, name="inscription"),
    path("stats/etape/", views.etape_atteinte, name="etape_atteinte"),
    path("sante/", views.sante, name="sante"),
]
