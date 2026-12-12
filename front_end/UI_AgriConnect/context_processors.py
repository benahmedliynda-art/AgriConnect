def current_user(request):
    """Rend l'utilisateur connecté (stocké en session) disponible dans les templates."""
    return {"current_user": request.session.get("user")}
