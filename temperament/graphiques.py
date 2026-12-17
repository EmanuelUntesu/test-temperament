"""Coordonnées des graphiques SVG (radar et évolution).

Les graphiques sont dessinés côté serveur : pas de librairie JavaScript,
ça marche aussi à l'impression et dans le PDF.
"""
import math

from .calcul import TEMPERAMENTS
from .contenu import PROFILS


def _point(cx, cy, rayon, angle):
    return round(cx + rayon * math.cos(angle), 1), round(cy + rayon * math.sin(angle), 1)


def _angles():
    # Premier axe en haut, puis sens horaire
    return [-math.pi / 2 + i * 2 * math.pi / len(TEMPERAMENTS) for i in range(len(TEMPERAMENTS))]


def radar(profil, taille=360, marge=72):
    cx = cy = taille / 2
    r_max = taille / 2 - marge
    angles = _angles()

    def polygone(valeurs):
        pts = [_point(cx, cy, r_max * v / 100, a) for v, a in zip(valeurs, angles)]
        return " ".join(f"{x},{y}" for x, y in pts)

    grille = [polygone([niveau] * len(angles)) for niveau in (25, 50, 75, 100)]
    axes = []
    for t, a in zip(TEMPERAMENTS, angles):
        x, y = _point(cx, cy, r_max, a)
        lx, ly = _point(cx, cy, r_max + 22, a)
        ancre = "middle" if abs(lx - cx) < 1 else ("start" if lx > cx else "end")
        px, py = _point(cx, cy, r_max * profil[t] / 100, a)
        axes.append({
            "x": x, "y": y, "lx": lx, "ly": ly + (4 if abs(ly - cy) < 1 else (14 if ly > cy else -6)),
            "ancre": ancre, "nom": PROFILS[t]["nom"], "valeur": profil[t],
            "px": px, "py": py, "couleur": PROFILS[t]["couleur"],
        })
    return {
        "taille": taille, "cx": cx, "cy": cy,
        "grille": grille, "axes": axes,
        "forme": polygone([profil[t] for t in TEMPERAMENTS]),
    }


def evolution(resultats, largeur=640, hauteur=260):
    """resultats : du plus ancien au plus récent."""
    g, d, h, b = 40, 16, 16, 34  # marges gauche, droite, haut, bas
    n = len(resultats)
    if n < 2:
        return None
    pas = (largeur - g - d) / (n - 1)

    def y(v):
        return round(h + (hauteur - h - b) * (1 - v / 100), 1)

    xs = [round(g + i * pas, 1) for i in range(n)]
    series = []
    for t in TEMPERAMENTS:
        points = [{"x": x, "y": y(getattr(r, t)), "v": getattr(r, t)} for x, r in zip(xs, resultats)]
        series.append({
            "nom": PROFILS[t]["nom"], "couleur": PROFILS[t]["couleur"], "points": points,
            "trace": " ".join(f"{p['x']},{p['y']}" for p in points),
        })
    # Une étiquette de date sur deux ou trois si beaucoup de tests
    saut = max(1, math.ceil(n / 8))
    dates = [
        {"x": x, "date": r.date, "ancre": "start" if i == 0 else ("end" if i == n - 1 else "middle")}
        for i, (x, r) in enumerate(zip(xs, resultats))
        if i % saut == 0 or i == n - 1
    ]
    lignes = [{"y": y(v), "v": v} for v in (0, 25, 50, 75, 100)]
    return {
        "largeur": largeur, "hauteur": hauteur, "g": g, "d": largeur - d,
        "bas": hauteur - b, "series": series, "dates": dates, "lignes": lignes,
    }


def courbes_jours(jours, series, largeur=760, hauteur=240):
    """Courbes par jour pour l'admin. series : [(nom, couleur, [valeur par jour]), ...]"""
    g, d, h, b = 36, 12, 14, 28
    n = len(jours)
    maxi = max([v for _, _, valeurs in series for v in valeurs] + [1])
    # Graduation ronde : 1, 2, 5, 10, 20, 50...
    pas_y = next(p for p in (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 10**9) if maxi / p <= 5)
    haut = math.ceil(maxi / pas_y) * pas_y
    pas_x = (largeur - g - d) / max(n - 1, 1)

    def y(v):
        return round(h + (hauteur - h - b) * (1 - v / haut), 1)

    xs = [round(g + i * pas_x, 1) for i in range(n)]
    courbes = [{
        "nom": nom, "couleur": couleur, "total": sum(valeurs),
        "trace": " ".join(f"{x},{y(v)}" for x, v in zip(xs, valeurs)),
    } for nom, couleur, valeurs in series]
    saut = max(1, math.ceil(n / 8))
    dates = [{"x": x, "jour": j} for i, (x, j) in enumerate(zip(xs, jours)) if (n - 1 - i) % saut == 0]
    lignes = [{"y": y(v), "v": v} for v in range(0, haut + 1, pas_y)]
    return {
        "largeur": largeur, "hauteur": hauteur, "g": g, "d": largeur - d, "bas": hauteur - b,
        "courbes": courbes, "dates": dates, "lignes": lignes,
    }


def barres(compteurs, couleur="#5b4bdb"):
    """[(nom, nombre), ...] -> lignes avec pourcentage du total et largeur relative au plus grand."""
    total = sum(n for _, n in compteurs)
    maxi = max((n for _, n in compteurs), default=0)
    return [{
        "nom": nom, "n": n, "couleur": couleur,
        "part": n / total * 100 if total else 0,
        "largeur": n / maxi * 100 if maxi else 0,
    } for nom, n in compteurs]
