"""Export PDF d'un résultat, avec ReportLab."""
import io
from pathlib import Path

from django.conf import settings
from django.utils import formats, timezone
from django.utils.translation import gettext as _
from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.fonts import addMapping
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from .calcul import TEMPERAMENTS
from .contenu import PROFILS
from .graphiques import radar


def _polices():
    """DejaVu si elle est installée (accents roumains), sinon Helvetica."""
    normale, grasse = Path(settings.PDF_POLICE), Path(settings.PDF_POLICE_GRAS)
    if normale.exists() and grasse.exists():
        if "Texte" not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont("Texte", str(normale)))
            pdfmetrics.registerFont(TTFont("Texte-Gras", str(grasse)))
            # Pour que <b> fonctionne dans les paragraphes
            addMapping("Texte", 0, 0, "Texte")
            addMapping("Texte", 1, 0, "Texte-Gras")
        return "Texte", "Texte-Gras"
    return "Helvetica", "Helvetica-Bold"


def _dessin_radar(profil, police):
    r = radar(profil, taille=210, marge=40)
    t = r["taille"]
    d = Drawing(t, t)

    def pts(chaine):
        # SVG a l'axe Y vers le bas, ReportLab vers le haut
        valeurs = []
        for paire in chaine.split():
            x, y = paire.split(",")
            valeurs += [float(x), t - float(y)]
        return valeurs

    gris = colors.HexColor("#c9cfd8")
    for poly in r["grille"]:
        d.add(Polygon(pts(poly), strokeColor=gris, fillColor=None, strokeWidth=0.6))
    for axe in r["axes"]:
        d.add(Line(r["cx"], t - r["cy"], axe["x"], t - axe["y"], strokeColor=gris, strokeWidth=0.6))
        d.add(String(axe["lx"], t - axe["ly"], str(axe["nom"]),
                     fontName=police, fontSize=8, textAnchor=axe["ancre"]))
    d.add(Polygon(pts(r["forme"]), strokeColor=colors.HexColor("#5b4bdb"),
                  fillColor=colors.Color(0.36, 0.29, 0.86, alpha=0.25), strokeWidth=1.5))
    return d


def _barres(profil, police):
    largeur, hauteur = 300, 4 * 22
    d = Drawing(largeur, hauteur)
    for i, t in enumerate(sorted(TEMPERAMENTS, key=lambda t: profil[t], reverse=True)):
        y = hauteur - (i + 1) * 22 + 6
        d.add(String(0, y + 3, str(PROFILS[t]["nom"]), fontName=police, fontSize=9))
        d.add(Rect(90, y, 170, 10, fillColor=colors.HexColor("#eceff4"), strokeColor=None))
        d.add(Rect(90, y, 170 * profil[t] / 100, 10, fillColor=colors.HexColor(PROFILS[t]["couleur"]), strokeColor=None))
        d.add(String(268, y + 1, f"{profil[t]:.0f} %", fontName=police, fontSize=9))
    return d


def generer_pdf(resultat):
    police, gras = _polices()
    tampon = io.BytesIO()
    doc = SimpleDocTemplate(tampon, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=16 * mm, bottomMargin=16 * mm,
                            title=_("Profil de tempérament"))

    texte = ParagraphStyle("texte", fontName=police, fontSize=10, leading=14)
    petit = ParagraphStyle("petit", parent=texte, fontSize=8.5, textColor=colors.HexColor("#6b7280"))
    titre = ParagraphStyle("titre", fontName=gras, fontSize=20, leading=24, spaceAfter=4)
    sous_titre = ParagraphStyle("sous_titre", fontName=gras, fontSize=12.5, leading=16, spaceBefore=10, spaceAfter=4)

    profil = resultat.profil
    dom = PROFILS[resultat.dominant]
    date = formats.date_format(timezone.localtime(resultat.date), "DATETIME_FORMAT")

    elements = [
        Paragraph(_("Profil de tempérament"), titre),
        Paragraph(_("Test passé le %(date)s") % {"date": date}, petit),
        Spacer(1, 8),
        Paragraph(_("Tempérament dominant : <b>%(nom)s</b>") % {"nom": dom["nom"]}, texte),
        Spacer(1, 6),
    ]
    tableau = Table([[_dessin_radar(profil, police), _barres(profil, police)]], colWidths=[80 * mm, 95 * mm])
    tableau.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    elements += [tableau, Paragraph(str(dom["titre"]), sous_titre), Paragraph(str(dom["description"]), texte)]

    elements.append(Paragraph(_("Points forts"), sous_titre))
    elements += [Paragraph(f"• {f}", texte) for f in dom["forces"]]
    elements.append(Paragraph(_("Pistes de progression"), sous_titre))
    elements += [Paragraph(f"• {c}", texte) for c in dom["conseils"]]

    elements += [Spacer(1, 14), Paragraph(
        _("Ce test est un outil de réflexion personnelle, pas un diagnostic psychologique."), petit)]

    doc.build(elements)
    return tampon.getvalue()
