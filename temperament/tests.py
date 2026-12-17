from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .calcul import BAREME, CLE, TEMPERAMENTS, calculer_profil, dominant, scores_bruts
from .graphiques import evolution, radar
from .models import Compteur, Resultat, Visite
from .questions import NB_ETAPES, QUESTIONS


def reponses_post(valeur="oui", sauf=()):
    return {f"q{n}": valeur for n in range(1, len(QUESTIONS) + 1) if n not in sauf}


class CalculTests(TestCase):
    def test_80_questions_en_8_etapes(self):
        self.assertEqual(len(QUESTIONS), 80)
        self.assertEqual(NB_ETAPES, 8)

    def test_cle_coherente(self):
        for t in TEMPERAMENTS:
            self.assertTrue(all(1 <= n <= 80 for n in CLE[t]))
            # Le barème doit couvrir tous les scores possibles
            self.assertGreaterEqual(len(BAREME[t]), len(CLE[t]) + 1)

    def test_profil_ideal_flegmatique(self):
        reponses = dict(CLE["flegmatique"])
        self.assertEqual(scores_bruts(reponses)["flegmatique"], len(CLE["flegmatique"]))
        score_max = len(CLE["flegmatique"])
        self.assertEqual(calculer_profil(reponses)["flegmatique"], BAREME["flegmatique"][score_max])

    def test_aucune_reponse(self):
        profil = calculer_profil({})
        self.assertEqual(set(profil), set(TEMPERAMENTS))
        self.assertTrue(all(v == 0 for v in profil.values()))

    def test_dominant(self):
        self.assertEqual(dominant({"colerique": 10, "sanguin": 80, "flegmatique": 5, "melancolique": 50}), "sanguin")

    def test_graphiques(self):
        r = radar({"colerique": 100, "sanguin": 0, "flegmatique": 50, "melancolique": 25})
        self.assertEqual(len(r["axes"]), 4)
        self.assertEqual(len(r["grille"]), 4)
        self.assertIsNone(evolution([]))


class ParcoursTests(TestCase):
    def test_accueil(self):
        r = self.client.get(reverse("accueil"))
        self.assertContains(r, reverse("questionnaire"))

    def test_test_sans_compte(self):
        r = self.client.post(reverse("questionnaire"), reponses_post())
        res = Resultat.objects.get()
        self.assertIsNone(res.utilisateur)
        self.assertRedirects(r, res.get_absolute_url())
        self.assertEqual(len(res.reponses), 80)
        # Le propriétaire anonyme voit son résultat
        self.assertEqual(self.client.get(res.get_absolute_url()).status_code, 200)

    def test_reponses_manquantes(self):
        r = self.client.post(reverse("questionnaire"), reponses_post(sauf={3, 42}))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.context["manquantes"], [3, 42])
        self.assertFalse(Resultat.objects.exists())

    def test_resultat_prive_par_defaut(self):
        self.client.post(reverse("questionnaire"), reponses_post())
        res = Resultat.objects.get()
        autre = self.client_class()
        self.assertEqual(autre.get(res.get_absolute_url()).status_code, 404)
        self.assertEqual(autre.get(reverse("pdf", args=[res.jeton])).status_code, 404)

    def test_partage(self):
        self.client.post(reverse("questionnaire"), reponses_post())
        res = Resultat.objects.get()
        autre = self.client_class()
        # Un inconnu ne peut pas activer le partage
        self.assertEqual(autre.post(reverse("partager", args=[res.jeton]), {"public": "1"}).status_code, 404)

        self.client.post(reverse("partager", args=[res.jeton]), {"public": "1"})
        self.assertEqual(autre.get(res.get_absolute_url()).status_code, 200)

        self.client.post(reverse("partager", args=[res.jeton]), {"public": "0"})
        self.assertEqual(autre.get(res.get_absolute_url()).status_code, 404)

    def test_pdf(self):
        self.client.post(reverse("questionnaire"), reponses_post())
        res = Resultat.objects.get()
        r = self.client.get(reverse("pdf", args=[res.jeton]))
        self.assertEqual(r["Content-Type"], "application/pdf")
        self.assertTrue(r.content.startswith(b"%PDF"))

    def test_inscription_rattache_le_test_anonyme(self):
        self.client.post(reverse("questionnaire"), reponses_post())
        r = self.client.post(reverse("inscription"), {
            "username": "marie", "password1": "Un-mot-de-passe-solide-42", "password2": "Un-mot-de-passe-solide-42",
        })
        self.assertRedirects(r, reverse("historique"))
        self.assertEqual(Resultat.objects.get().utilisateur.username, "marie")

    def test_connexion_rattache_le_test_anonyme(self):
        User.objects.create_user("paul", password="Un-mot-de-passe-solide-42")
        self.client.post(reverse("questionnaire"), reponses_post("non"))
        self.client.post(reverse("login"), {"username": "paul", "password": "Un-mot-de-passe-solide-42"})
        self.assertEqual(Resultat.objects.get().utilisateur.username, "paul")


class HistoriqueTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("lea", password="Un-mot-de-passe-solide-42")
        self.client.force_login(self.user)

    def test_connexion_requise(self):
        self.client.logout()
        r = self.client.get(reverse("historique"))
        self.assertEqual(r.status_code, 302)

    def test_evolution_apres_deux_tests(self):
        self.client.post(reverse("questionnaire"), reponses_post("oui"))
        r = self.client.get(reverse("historique"))
        self.assertIsNone(r.context["evolution"])
        self.client.post(reverse("questionnaire"), reponses_post("non"))
        r = self.client.get(reverse("historique"))
        self.assertIsNotNone(r.context["evolution"])
        self.assertContains(r, "<polyline", count=4)

    def test_on_ne_voit_que_ses_resultats(self):
        autre = User.objects.create_user("tom", password="x")
        res = Resultat.objects.create(utilisateur=autre, colerique=1, sanguin=2, flegmatique=3, melancolique=4)
        self.assertEqual(self.client.get(res.get_absolute_url()).status_code, 404)
        self.assertEqual(self.client.post(reverse("supprimer", args=[res.jeton])).status_code, 404)

    def test_suppression(self):
        self.client.post(reverse("questionnaire"), reponses_post())
        res = Resultat.objects.get()
        self.client.post(reverse("supprimer", args=[res.jeton]))
        self.assertFalse(Resultat.objects.exists())


class AdminEtLanguesTests(TestCase):
    def test_statistiques_admin(self):
        admin = User.objects.create_superuser("admin", password="x")
        Resultat.objects.create(colerique=90, sanguin=10, flegmatique=5, melancolique=20)
        self.client.force_login(admin)
        r = self.client.get(reverse("admin:temperament_statistiques"))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.context["total"], 1)

    def test_statistiques_avec_visites(self):
        self.client.get(reverse("questionnaire"))
        self.client.get(reverse("questionnaire"))
        self.client.post(reverse("questionnaire"), reponses_post())
        admin = User.objects.create_superuser("admin", password="x")
        self.client.force_login(admin)
        r = self.client.get(reverse("admin:temperament_statistiques"))
        self.assertEqual(r.context["commences"], 2)
        self.assertEqual(r.context["taux"], 50)
        self.assertEqual(r.context["par_mois"][0]["commences"], 2)

    def test_visites_comptees(self):
        self.client.get(reverse("accueil"))
        self.client.get(reverse("accueil"))
        self.client.get(reverse("questionnaire"))
        self.client.get(reverse("accueil"), headers={"user-agent": "Googlebot/2.1"})
        self.assertEqual(Visite.objects.get(page=Visite.ACCUEIL).nombre, 2)
        self.assertEqual(Visite.objects.get(page=Visite.TEST).nombre, 1)

    def test_admin_pas_compte(self):
        admin = User.objects.create_superuser("admin", password="x")
        self.client.force_login(admin)
        self.client.get(reverse("accueil"))
        self.assertFalse(Visite.objects.exists())
        r = self.client.get(reverse("admin:temperament_statistiques"))
        self.assertEqual(r.context["visites"], 0)
        self.assertIsNone(r.context["taux"])

    def test_statistiques_reservees_au_staff(self):
        r = self.client.get(reverse("admin:temperament_statistiques"))
        self.assertEqual(r.status_code, 302)

    def test_trois_langues(self):
        textes = {"fr": "Commencer le test", "en": "Start the test", "ro": "Începe testul"}
        for code, texte in textes.items():
            r = self.client.get(reverse("accueil"), headers={"accept-language": code})
            self.assertContains(r, texte, msg_prefix=code)

    def test_anglais_par_defaut(self):
        for entete in ("", "de-DE,de;q=0.9", "es"):
            r = self.client.get(reverse("accueil"), headers={"accept-language": entete})
            self.assertContains(r, "Start the test", msg_prefix=entete or "vide")

    def test_navigateur_francophone(self):
        r = self.client.get(reverse("accueil"), headers={"accept-language": "fr-CA,en;q=0.5"})
        self.assertContains(r, "Commencer le test")

    def test_choix_manuel_garde(self):
        self.client.post("/i18n/setlang/", {"language": "fr", "next": "/"})
        r = self.client.get(reverse("accueil"), headers={"accept-language": "de"})
        self.assertContains(r, "Commencer le test")

    def test_sante(self):
        self.assertEqual(self.client.get("/sante/").content, b"ok")


class StatistiquesTests(TestCase):
    def nombre(self, type_, valeur=""):
        c = Compteur.objects.filter(type=type_, valeur=valeur).first()
        return c.nombre if c else 0

    def test_source_et_appareil_a_l_arrivee(self):
        iphone = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) Mobile/15E148"
        self.client.get(reverse("accueil"), headers={"referer": "https://l.facebook.com/", "user-agent": iphone})
        self.client.get(reverse("accueil"), headers={"accept-language": "ro"})
        # Navigation interne : pas une nouvelle arrivée
        self.client.get(reverse("questionnaire"), headers={"referer": "http://testserver/"})
        self.assertEqual(self.nombre(Compteur.SOURCE, "Facebook"), 1)
        self.assertEqual(self.nombre(Compteur.SOURCE, "Direct"), 1)
        self.assertEqual(self.nombre(Compteur.APPAREIL, "mobile"), 1)
        self.assertEqual(self.nombre(Compteur.APPAREIL, "ordinateur"), 1)
        self.assertEqual(self.nombre(Compteur.LANGUE, "ro"), 1)
        self.assertEqual(Compteur.objects.filter(type=Compteur.SOURCE).count(), 2)

    def test_etape_atteinte(self):
        self.assertEqual(self.client.post(reverse("etape_atteinte"), {"n": "3"}).status_code, 204)
        self.assertEqual(self.client.post(reverse("etape_atteinte"), {"n": "42"}).status_code, 400)
        self.assertEqual(self.client.post(reverse("etape_atteinte"), {"n": "x"}).status_code, 400)
        self.assertEqual(self.nombre(Compteur.ETAPE, "3"), 1)

    def test_duree_enregistree(self):
        self.client.post(reverse("questionnaire"), {**reponses_post(), "duree": "540"})
        self.client.post(reverse("questionnaire"), {**reponses_post(), "duree": "n'importe quoi"})
        self.assertEqual(sorted(Resultat.objects.values_list("duree", flat=True), key=str), [540, None])

    def test_pdf_et_lien_partage(self):
        res = Resultat.objects.create(colerique=50, sanguin=50, flegmatique=50, melancolique=50, public=True)
        self.client.get(reverse("resultat", args=[res.jeton]))
        self.client.get(reverse("pdf", args=[res.jeton]))
        self.assertEqual(self.nombre(Compteur.PARTAGE), 1)
        self.assertEqual(self.nombre(Compteur.PDF), 1)

    def test_page_complete(self):
        membre = User.objects.create_user("marie", password="x")
        for _ in range(2):
            Resultat.objects.create(utilisateur=membre, colerique=60, sanguin=40, flegmatique=20, melancolique=30, duree=600)
        self.client.get(reverse("accueil"), headers={"referer": "https://www.linkedin.com/"})
        self.client.get(reverse("questionnaire"))
        for n in range(1, 9):
            self.client.post(reverse("etape_atteinte"), {"n": n})
        admin = User.objects.create_superuser("admin", password="x")
        self.client.force_login(admin)
        r = self.client.get(reverse("admin:temperament_statistiques"))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.context["revenus"], 1)
        self.assertEqual(r.context["membres"], 1)
        self.assertEqual(r.context["duree_mediane"], 10)
        self.assertEqual(r.context["entonnoir"][0]["n"], 1)
        self.assertContains(r, "LinkedIn")
        self.assertContains(r, "<polyline", count=3)
        # Coordonnées SVG avec un point, même en roumain (virgule décimale)
        r = self.client.get(reverse("admin:temperament_statistiques"), headers={"accept-language": "ro"})
        self.assertNotRegex(r.content.decode(), r'y1="\d+,\d"')
