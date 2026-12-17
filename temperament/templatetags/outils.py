from django import template

register = template.Library()


@register.filter
def cle(dico, valeur):
    """{{ dico|cle:x }} : accès à un dictionnaire depuis un gabarit."""
    return dico.get(valeur) if dico else None
