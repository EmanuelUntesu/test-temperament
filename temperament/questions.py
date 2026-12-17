"""Les 80 affirmations du questionnaire, découpées en 8 étapes de 10."""
from django.utils.translation import gettext_lazy as _

QUESTIONS = [
    _("Je réussis là où d'autres échouent, non pas grâce à de meilleurs plans, mais parce que je persévère quand les autres se découragent et abandonnent."),
    _("Ma nature calme m'aide à rester serein face à l'agitation et au stress."),
    _("Quand je fais des projets, je pense avoir la capacité d'identifier assez précisément les obstacles et les dangers."),
    _("L'enthousiasme de certaines personnes m'agace et je pense qu'il m'arrive de les « piquer »."),
    _("D'habitude, j'attends que les autres engagent la conversation avec moi ou m'abordent."),
    _("Mes aptitudes de leader sont le résultat de ma persévérance et de mes efforts. Ce n'est pas un don naturel."),
    _("J'ai du mal à parler aux autres, mais il m'est facile de les évaluer et de les analyser."),
    _("Je suis souvent en retard aux rendez-vous et je remarque que j'oublie les décisions qui ont été prises."),
    _("Je n'ai pas énormément d'amis, mais je suis profondément attaché à ceux que j'ai."),
    _("Je suis influencé par les gens et les situations. Par exemple, si les autres sont travailleurs, je le suis aussi ; s'ils sont paresseux, je le deviens aussi."),
    _("Je sais toujours ce que j'ai à faire et je ne suis pas satisfait tant que mon travail n'est pas terminé."),
    _("En général, je préfère les activités solitaires (comme la lecture) aux activités de groupe."),
    _("Je reviens sans cesse sur mes décisions, en me demandant si j'ai fait le bon choix."),
    _("Parfois, j'aide quelqu'un à contrecœur parce que je sais que je pourrais élaborer un plan meilleur et plus simple."),
    _("Je pense souvent aux personnes qui m'ont offensé. Je ne les oublie pas."),
    _("J'aime profiter de la vie et il semble que mon attitude soit contagieuse pour mon entourage."),
    _("Je m'analyse souvent et je revis les événements du passé."),
    _("J'ai l'esprit vif et je suis capable de faire d'excellents plans, même à long terme."),
    _("Je serais peut-être plus sociable si je ne craignais pas d'être rejeté par les autres."),
    _("J'aime être là où il se passe quelque chose."),
    _("Je suis attristé quand les autres m'ignorent ou m'évitent."),
    _("Certains disent que je suis né pour être un leader, à cause de ma tendance à prendre les commandes."),
    _("Je sais où je veux aller et, en général, je m'efforce d'y parvenir."),
    _("En général, je n'oublie pas ceux qui m'ont offensé."),
    _("Je m'émeus rapidement. Tout ce qui se passe autour de moi m'affecte."),
    _("Il faut qu'il arrive quelque chose d'extraordinaire pour que je sois ému ou touché."),
    _("Mes réactions émotionnelles sont équilibrées."),
    _("Quand je vois deux personnes rire, je me demande si elles ne se moquent pas de moi."),
    _("Mon humeur est assez constante, sans trop d'oscillations."),
    _("Mes amis me décriraient comme quelqu'un de détendu, avec un tempérament équilibré."),
    _("Je devrais mieux me connaître ; j'ai tendance à sous-estimer mes capacités."),
    _("Si je dois faire quelque chose, je le fais, aussi désagréable que ce soit."),
    _("Je pense souvent à mes rêves, mes espoirs et mes aspirations."),
    _("Je peux accepter mes échecs sans devenir déprimé ou en colère."),
    _("Je me fais de nouveaux amis si facilement que j'ai tendance à oublier les anciens."),
    _("J'aime faire partie de différents groupes et avoir des centres d'intérêt variés."),
    _("J'ai tendance à avoir des pensées pessimistes et sombres."),
    _("J'ai souvent du mal à terminer ce que j'ai commencé."),
    _("En société, je suis spontané et bavard."),
    _("D'habitude, je ne me sens pas à l'aise en groupe."),
    _("J'aime les gens et j'ai tendance à toujours vouloir être entouré."),
    _("Je pense que je ne devrais pas être aussi capricieux et sensible."),
    _("Je suis généralement sur la défensive, plutôt qu'offensif."),
    _("Parfois, je songe à me venger du mal que l'on m'a fait."),
    _("Les obstacles me rendent encore plus déterminé."),
    _("J'ai une vie intérieure profonde."),
    _("J'aime organiser mes projets à l'avance."),
    _("Je suis amical. Je suis plein de vie et j'aime croquer la vie à pleines dents."),
    _("Il semble que je sois, par nature, un assez bon médiateur."),
    _("Mes amis me considèrent comme quelqu'un de diplomate."),
    _("Je suis assez indulgent envers les autres."),
    _("D'habitude, j'organise très bien mon travail."),
    _("Quand les choses tournent mal, je n'abandonne pas ; au contraire, je suis plus déterminé à les mener à bien."),
    _("J'ai le don de résoudre les problèmes."),
    _("Je suis calme, paisible et équilibré."),
    _("J'ai tendance à me vexer très facilement."),
    _("Je me considère comme une personne sociable et de bonne humeur."),
    _("J'ai tendance à m'apitoyer sur mon sort."),
    _("Je suis quelqu'un d'assez courageux en public."),
    _("L'un de mes points forts est ma forte volonté."),
    _("Je me sens très bien quand je participe à des fêtes ou célébrations."),
    _("En général, il m'est facile de me faire de nouveaux amis."),
    _("Mon style de vie est rapide, vif et actif."),
    _("Je dois apprendre à ne pas m'inquiéter autant."),
    _("D'habitude, j'agis et je parle lentement et calmement."),
    _("J'ai tendance à ressasser les mêmes choses."),
    _("Je suis quelqu'un avec qui il est assez facile de s'entendre."),
    _("En règle générale, je finis ce que je commence."),
    _("Il est rare que je sois bouleversé."),
    _("Je manque rarement de mots."),
    _("D'habitude, je profite pleinement de la vie."),
    _("Mes amis diraient que je suis extraverti (ouvert)."),
    _("Je suis souvent enclin à m'auto-analyser."),
    _("Les tâches inachevées me dérangent beaucoup."),
    _("Je ne me mets pas facilement en colère."),
    _("D'habitude, je travaille dur et avec persévérance."),
    _("Je n'aime pas les personnes qui s'opposent à moi."),
    _("Il m'arrive rarement de me mettre en colère ou d'être submergé par mes émotions."),
    _("J'ai du mal à me faire de nouveaux amis."),
    _("Je ne devrais peut-être pas être aussi paresseux."),
]

# Numérotation à partir de 1, comme dans la grille de correction.
QUESTIONS_NUMEROTEES = list(enumerate(QUESTIONS, start=1))

TAILLE_ETAPE = 10
NB_ETAPES = len(QUESTIONS) // TAILLE_ETAPE


def etapes():
    """Renvoie la liste des étapes, chacune avec ses 10 questions."""
    return [
        QUESTIONS_NUMEROTEES[i : i + TAILLE_ETAPE]
        for i in range(0, len(QUESTIONS_NUMEROTEES), TAILLE_ETAPE)
    ]
