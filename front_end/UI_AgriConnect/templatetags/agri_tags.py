"""Petits filtres pour les avatars : initiales + couleur stable selon le nom."""
from django import template

register = template.Library()

# Couleurs de fond (assorties au thème vert) et couleur du texte associée
PALETTE = [
    ("#134E3A", "#6EE7B7"), ("#1E3A5F", "#93C5FD"), ("#4A2C55", "#E9B5F5"),
    ("#5A3A12", "#FCD34D"), ("#123F44", "#67E8F9"), ("#4B1E2A", "#FDA4AF"),
]


@register.filter
def initials(name):
    """« Amina Khelifi » -> « AK »"""
    parts = [p for p in str(name or "").split() if p]
    if not parts:
        return "?"
    letters = parts[0][0] + (parts[-1][0] if len(parts) > 1 else "")
    return letters.upper()


@register.filter
def avatar_style(name):
    """Style CSS (fond + texte) toujours identique pour un même nom."""
    key = sum(ord(c) for c in str(name or ""))
    bg, fg = PALETTE[key % len(PALETTE)]
    return f"background:{bg};color:{fg}"
