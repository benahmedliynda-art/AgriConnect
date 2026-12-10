from django.contrib import messages
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .api import ApiError, Client
from .decorators import dashboard_for, login_required_jwt, role_required


# ----------------------------------------------------------------- public
def home(request):
    return render(request, "agri/home.html")


def login_view(request):
    user = request.session.get("user")
    if user:
        return redirect(dashboard_for(user["role"]))

    errors, email = [], ""
    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        try:
            Client(request.session).login(email, password)
            request.session.cycle_key()
            nxt = request.GET.get("next", "")
            if nxt and url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}):
                return redirect(nxt)
            return redirect(dashboard_for(request.session["user"]["role"]))
        except ApiError as e:
            errors = e.messages
    return render(request, "agri/login.html", {"errors": errors, "email": email})


def register_view(request):
    if request.session.get("user"):
        return redirect(dashboard_for(request.session["user"]["role"]))

    errors, form = [], {"role": "farmer"}
    if request.method == "POST":
        form = {
            k: request.POST.get(k, "").strip()
            for k in ("role", "name", "email", "phone", "address")
        }
        password, password2 = request.POST.get("password", ""), request.POST.get("password2", "")
        if form["role"] not in ("farmer", "engineer"):
            errors.append("Choisissez un rôle : agriculteur ou ingénieur.")
        if password != password2:
            errors.append("Les mots de passe ne correspondent pas.")
        if not errors:
            client = Client(request.session)
            try:
                account = client.register(form["email"], password, form["role"])
            except ApiError as e:
                errors = e.messages
            else:
                try:
                    client.create_profile(
                        form["role"], account["id"], form["name"], form["phone"], form["address"]
                    )
                    messages.success(request, "Compte créé avec succès. Vous pouvez vous connecter.")
                except ApiError as e:
                    messages.warning(
                        request,
                        "Compte créé, mais le profil n'a pas pu être enregistré : "
                        + " ".join(e.messages),
                    )
                return redirect("login")
    return render(request, "agri/register.html", {"errors": errors, "form": form})


def logout_view(request):
    if request.session.get("user"):
        Client(request.session).logout()
    request.session.flush()
    return redirect("login")


# -------------------------------------------------------------- agriculteur
@login_required_jwt
@role_required("farmer")
def farmer_dashboard(request):
    demands = Client(request.session).demands()
    return render(request, "agri/farmer_dashboard.html", {"nb_demands": len(demands)})


@login_required_jwt
@role_required("farmer")
def engineers(request):
    client = Client(request.session)
    q = request.GET.get("q", "").strip()
    spec = request.GET.get("spec", "").strip()
    loc = request.GET.get("loc", "").strip()

    everyone = client.engineers()
    specialties = sorted({s for e in everyone for s in e["specialty_names"]})
    locations = sorted({e["address"] for e in everyone if e["address"]})

    results = client.engineers(search=q, specialty=spec)
    if loc:
        results = [e for e in results if e["address"] == loc]

    return render(
        request,
        "agri/engineers.html",
        {"engineers": results, "specialties": specialties, "locations": locations,
         "q": q, "spec": spec, "loc": loc},
    )


@login_required_jwt
@role_required("farmer")
def engineer_profile(request, pk):
    try:
        engineer = Client(request.session).engineer(pk)
    except ApiError as e:
        messages.error(request, "Ingénieur introuvable." if e.status == 404 else " ".join(e.messages))
        return redirect("engineers")
    return render(request, "agri/engineer_profile.html", {"engineer": engineer})


@login_required_jwt
@role_required("farmer")
def send_request(request):
    client = Client(request.session)
    errors = []
    selected = request.POST.get("engineer_id") or request.GET.get("engineer", "")

    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        description = request.POST.get("description", "").strip()
        try:
            client.create_demand(
                engineer_id=int(selected),
                title=title,
                description=description,
                image=request.FILES.get("image"),
            )
            messages.success(request, "Demande envoyée avec succès.")
            return redirect("my_requests")
        except (TypeError, ValueError):
            errors = ["Veuillez sélectionner un ingénieur."]
        except ApiError as e:
            errors = e.messages

    # seuls les ingénieurs liés à un compte (user_id) peuvent recevoir une demande
    engineers_list = [e for e in client.engineers() if e.get("user_id")]
    return render(
        request,
        "agri/send_request.html",
        {
            "engineers": engineers_list,
            "selected": str(selected),
            "errors": errors,
            "title": request.POST.get("title", ""),
            "description": request.POST.get("description", ""),
        },
    )


@login_required_jwt
@role_required("farmer")
def my_requests(request):
    client = Client(request.session)
    demands = client.demands()
    names = {e["user_id"]: e["full_name"] for e in client.engineers() if e.get("user_id")}
    for d in demands:
        d["engineer_name"] = names.get(d["engineer_id"], "—")
    return render(request, "agri/my_requests.html", {"demands": demands})


# ---------------------------------------------------------------- ingénieur
@login_required_jwt
@role_required("engineer")
def engineer_dashboard(request):
    client = Client(request.session)
    demands = client.demands()
    names = client.farmer_names()
    for d in demands:
        d["farmer_name"] = names.get(d["farmer_id"], f"Agriculteur #{d['farmer_id']}")
    return render(request, "agri/engineer_dashboard.html", {"demands": demands})


@login_required_jwt
@role_required("engineer")
@require_POST
def demand_status(request, pk):
    status = request.POST.get("status")
    if status not in ("accepted", "rejected"):
        messages.error(request, "Statut invalide.")
        return redirect("engineer_dashboard")
    try:
        Client(request.session).set_demand_status(pk, status)
        messages.success(request, "Demande acceptée." if status == "accepted" else "Demande refusée.")
    except ApiError as e:
        for m in e.messages:
            messages.error(request, m)
    return redirect("engineer_dashboard")


# ------------------------------------------- pages communes (données d'exemple)
@login_required_jwt
def recommendations(request):
    return render(request, "agri/recommendations.html")


@login_required_jwt
def appointments(request):
    return render(request, "agri/appointments.html")


@login_required_jwt
def notifications(request):
    return render(request, "agri/notifications.html")
