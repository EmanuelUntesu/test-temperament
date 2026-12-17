"""Correction du questionnaire.

Chaque tempérament a sa propre grille : on compte un point quand la réponse
correspond à la clé, puis on convertit ce score brut en pourcentage avec le
barème du test d'origine.
"""

TEMPERAMENTS = ("colerique", "sanguin", "flegmatique", "melancolique")

# Clé de correction : numéro de question -> réponse attendue (True = oui)
CLE = {
    "flegmatique": {
        2: True, 25: False, 26: True, 27: True, 29: True, 30: True,
        34: True, 42: False, 43: False, 49: True, 50: True, 51: True,
        55: True, 56: False, 65: True, 67: True, 69: True, 75: True, 78: True,
    },
    "colerique": {
        1: True, 3: True, 6: True, 8: False, 10: False, 11: True,
        18: True, 23: True, 32: True, 38: False, 45: True, 47: True,
        52: True, 53: True, 54: True, 60: True, 68: True, 74: True, 76: True, 80: False,
    },
    "sanguin": {
        5: False, 7: False, 9: False, 12: False, 16: True, 19: False,
        20: True, 22: True, 35: True, 36: True, 39: True, 40: False,
        41: True, 48: True, 57: True, 59: True, 60: True, 61: True,
        62: True, 63: True, 70: True, 71: True, 72: True,
    },
    "melancolique": {
        4: True, 13: True, 14: True, 15: True, 17: True, 19: True,
        21: True, 24: True, 25: True, 28: True, 31: True, 33: True,
        34: False, 37: True, 42: True, 43: True, 44: True, 46: True,
        56: True, 58: True, 64: True, 66: True, 73: True, 77: True,
    },
}

# Barème : score brut -> pourcentage.
# Remarque : chaque barème a une case de plus que le nombre de questions de la
# clé (la question 79 n'est utilisée nulle part). Repris tel quel du test d'origine.
BAREME = {
    "flegmatique": [0, 1, 3, 6, 9, 13, 14, 23, 28, 33, 38, 43, 49, 55, 61, 68, 74, 81, 88, 94, 98],
    "colerique": [0, 0.3, 0.5, 1, 2, 4, 5, 8, 11, 14, 18, 24, 29, 35, 41, 48, 56, 65, 74, 83, 91, 97],
    "sanguin": [0, 1, 3, 5, 7, 9, 12, 16, 19, 23, 27, 32, 37, 42, 47, 52, 58, 63, 70, 76, 82, 89, 94, 97, 99],
    "melancolique": [0, 1, 4, 5, 12, 17, 18, 22, 28, 33, 38, 44, 49, 54, 59, 64, 69, 74, 78, 82, 86, 90, 93, 96, 98, 99],
}


def scores_bruts(reponses):
    """reponses : dict {numéro de question: bool}"""
    return {
        t: sum(1 for num, attendu in CLE[t].items() if reponses.get(num) == attendu)
        for t in TEMPERAMENTS
    }


def calculer_profil(reponses):
    """Renvoie {tempérament: pourcentage}."""
    profil = {}
    for t, score in scores_bruts(reponses).items():
        bareme = BAREME[t]
        profil[t] = bareme[min(score, len(bareme) - 1)]
    return profil


def dominant(profil):
    """Le tempérament le plus marqué (en cas d'égalité, l'ordre de TEMPERAMENTS tranche)."""
    return max(TEMPERAMENTS, key=lambda t: profil[t])
