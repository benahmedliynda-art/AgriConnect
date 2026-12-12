from functools import wraps
from urllib.parse import quote

from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse

from .api import AuthExpired


def dashboard_for(role):
    return "engineer_dashboard" if role == "engineer" else "farmer_dashboard"


def login_required_jwt(view):
    """Équivalent de @login_required (TP5) pour un utilisateur connecté via JWT."""

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.session.get("user"):
            return redirect(f"{reverse('login')}?next={quote(request.get_full_path())}")
        try:
            return view(request, *args, **kwargs)
        except AuthExpired:
            request.session.flush()
            messages.warning(request, "Votre session a expiré, veuillez vous reconnecter.")
            return redirect("login")

    return wrapper


def role_required(role):
    """Équivalent des classes de permission du TP6 (IsFarmer / IsEngineer)."""

    def decorator(view):
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            user = request.session["user"]
            if user["role"] != role:
                messages.error(request, "Cette page n'est pas accessible avec votre rôle.")
                return redirect(dashboard_for(user["role"]))
            return view(request, *args, **kwargs)

        return wrapper

    return decorator
