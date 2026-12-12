
"""
Client pour les microservices de la branche integration-backend :
auth, agriculture, demandes, réponses, rendez-vous, notifications.

Les pages ne parlent QU'À l'API : aucune requête directe à une base de données.
Les JWT sont stockés dans la session Django.
"""

import requests
from django.conf import settings
from django.utils import timezone
from django.utils.dateparse import parse_datetime

TIMEOUT = 10

FIELD_LABELS = {
    "username": "E-mail",
    "email": "E-mail",
    "password": "Mot de passe",
    "role": "Rôle",
    "title": "Sujet",
    "description": "Description",
    "engineer_id": "Ingénieur",
    "image": "Photo",
    "full_name": "Nom",
    "phone": "Téléphone",
    "address": "Adresse",
    "content": "Réponse",
    "recommendation": "Recommandation",
    "date_time": "Date",
    "location": "Lieu",
}

APPOINTMENT_STATUS = {
    "pending": ("En attente", "wait"),
    "confirmed": ("Confirmé", "done"),
    "cancelled": ("Annulé", "cancel"),
}

STATUS_LABELS = {
    "pending": ("En attente", "wait"),
    "accepted": ("Acceptée", "prog"),
    "rejected": ("Refusée", "cancel"),
    "completed": ("Terminée", "done"),
}


class ApiError(Exception):
    def __init__(self, messages, status=None):
        self.messages = messages if isinstance(messages, list) else [messages]
        self.status = status
        super().__init__("; ".join(self.messages))


class AuthExpired(Exception):
    """Le token d'accès ET le refresh token ne sont plus valides."""


def extract_errors(resp):
    try:
        data = resp.json()
    except ValueError:
        return [f"Erreur inattendue du serveur ({resp.status_code})."]

    messages = []

    if isinstance(data, dict):
        for key, val in data.items():
            for v in val if isinstance(val, list) else [val]:
                v = str(v)

                if key in ("detail", "error", "message", "non_field_errors"):
                    messages.append(v)
                elif key == "username" and "already exists" in v:
                    messages.append("Cette adresse e-mail est déjà utilisée.")
                else:
                    messages.append(f"{FIELD_LABELS.get(key, key)} : {v}")

    elif isinstance(data, list):
        messages = [str(x) for x in data]

    return messages or [
        f"Erreur inattendue du serveur ({resp.status_code})."
    ]


class Client:

    def __init__(self, session):
        self.session = session

    # ------------------------------------------------------------ bas niveau

    def _send(self, method, url, token=None, **kwargs):
        headers = {"Host": "localhost"}

        if token:
            headers["Authorization"] = f"Bearer {token}"

        try:
            return requests.request(
                method,
                url,
                headers=headers,
                timeout=TIMEOUT,
                **kwargs
            )
        except requests.RequestException:
            raise ApiError(
                "Service indisponible : vérifiez que les serveurs auth (8000), "
                "agriculture (8001), réponses (8002), rendez-vous (8003), "
                "notifications (8004) et demandes (8005) sont lancés.",
                503,
            )

    def _refresh(self):
        refresh = self.session.get("refresh")

        if not refresh:
            return False

        try:
            r = requests.post(
                f"{settings.AUTH_API}/token/refresh/",
                json={"refresh": refresh},
                headers={"Host": "localhost"},
                timeout=TIMEOUT,
            )
        except requests.RequestException:
            return False

        if r.status_code != 200:
            return False

        data = r.json()
        self.session["access"] = data["access"]

        if "refresh" in data:
            self.session["refresh"] = data["refresh"]

        return True

    def call(self, method, url, auth=True, **kwargs):
        token = self.session.get("access") if auth else None

        r = self._send(method, url, token, **kwargs)

        if auth and r.status_code == 401:
            if self._refresh():
                r = self._send(
                    method, url, self.session["access"], **kwargs
                )

            if r.status_code == 401:
                raise AuthExpired()

        return r

    def _json(self, resp, ok=(200,)):
        if resp.status_code not in ok:
            print(
                f"[API ERROR] {resp.status_code} - "
                f"{resp.request.method} {resp.url}",
                flush=True,
            )
            raise ApiError(extract_errors(resp), resp.status_code)

        return resp.json()

    # ------------------------------------------------------------------ auth

    def register(self, email, password, role):
        r = self.call(
            "POST",
            f"{settings.AUTH_API}/register/",
            auth=False,
            json={
                "username": email,
                "email": email,
                "password": password,
                "role": role,
            },
        )
        return self._json(r, ok=(201,))

    def login(self, email, password):
        r = self.call(
            "POST",
            f"{settings.AUTH_API}/login/",
            auth=False,
            json={"username": email, "password": password},
        )

        if r.status_code == 401:
            raise ApiError(
                "Adresse e-mail ou mot de passe incorrect.", 401
            )

        tokens = self._json(r)

        self.session["access"] = tokens["access"]
        self.session["refresh"] = tokens["refresh"]

        profile = self._json(
            self.call("GET", f"{settings.AUTH_API}/profile/")
        )

        role = profile["role"]

        if role not in ("farmer", "engineer"):
            self.session.flush()
            raise ApiError(
                "Ce type de compte n'a pas d'espace sur le site.", 403
            )

        name = self.find_profile(role, profile["id"]) or profile["username"]

        self.session["user"] = {
            "id": profile["id"],
            "username": profile["username"],
            "email": profile["email"],
            "role": role,
            "name": name,
            "first_name": name.split()[0] if name else "",
            "avatar": "eng-profile.png" if role == "engineer" else "eng-2.png",
        }

    def logout(self):
        refresh = self.session.get("refresh")

        if refresh and self.session.get("access"):
            try:
                self._send(
                    "POST",
                    f"{settings.AUTH_API}/logout/",
                    self.session["access"],
                    json={"refresh": refresh},
                )
            except ApiError:
                pass

    # ----------------------------------------------------------- agriculture

    def create_profile(
        self, role, email, password, full_name, phone, address
    ):
        r = self.call(
            "POST",
            f"{settings.AUTH_API}/login/",
            auth=False,
            json={"username": email, "password": password},
        )

        token = self._json(r)["access"]
        endpoint = "farmers" if role == "farmer" else "engineers"

        user_id = self._json(
            self._send(
                "GET",
                f"{settings.AUTH_API}/profile/",
                token,
            )
        )["id"]

        r = self._send(
            "POST",
            f"{settings.AGRI_API}/{endpoint}/",
            token,
            json={
                "user_id": user_id,
                "full_name": full_name,
                "phone": phone,
                "address": address,
            },
        )

        return self._json(r, ok=(201,))

    def find_profile(self, role, user_id):
        endpoint = "farmers" if role == "farmer" else "engineers"

        try:
            items = self._json(
                self.call("GET", f"{settings.AGRI_API}/{endpoint}/")
            )
        except ApiError:
            return None

        for item in items:
            if item.get("user_id") == user_id:
                return item["full_name"]

        return None

    @staticmethod
    def _engineer(e):
        e["specialty_names"] = [
            s["name"] for s in e.get("specialties", [])
        ]
        e["avatar"] = f"eng-{e['id'] % 3 + 1}.png"
        return e

    def engineers(self, search="", specialty=""):
        params = {}

        if search:
            params["search"] = search

        if specialty:
            params["specialty"] = specialty

        r = self.call(
            "GET",
            f"{settings.AGRI_API}/engineers/",
            params=params,
        )

        return [self._engineer(e) for e in self._json(r)]

    def engineer(self, pk):
        r = self.call(
            "GET", f"{settings.AGRI_API}/engineers/{pk}/"
        )
        return self._engineer(self._json(r))

    def farmer_names(self):
        r = self.call("GET", f"{settings.AGRI_API}/farmers/")
        return {
            f["user_id"]: f["full_name"]
            for f in self._json(r)
            if f.get("user_id")
        }

    # --------------------------------------------------------------- demandes

    @staticmethod
    def _demand(d):
        d["created_at"] = (
            parse_datetime(d["created_at"])
            if d.get("created_at")
            else None
        )

        label, css = STATUS_LABELS.get(
            d["status"], (d["status"], "")
        )

        d["status_label"], d["status_class"] = label, css
        return d

    def demands(self):
        r = self.call(
            "GET", f"{settings.DEMAND_API}/demands/"
        )
        return [self._demand(d) for d in self._json(r)]

    def create_demand(self, engineer_id, title, description, image=None):
        files = None

        if image:
            files = {
                "image": (
                    image.name,
                    image.read(),
                    image.content_type,
                )
            }

        r = self.call(
            "POST",
            f"{settings.DEMAND_API}/demands/",
            data={
                "engineer_id": engineer_id,
                "title": title,
                "description": description,
            },
            files=files,
        )

        return self._json(r, ok=(201,))

    def set_demand_status(self, pk, status):
        r = self.call(
            "PATCH",
            f"{settings.DEMAND_API}/demands/{pk}/",
            json={"status": status},
        )
        return self._json(r)

    def demand(self, pk):
        r = self.call(
            "GET", f"{settings.DEMAND_API}/demands/{pk}/"
        )
        return self._demand(self._json(r))

    def engineer_names(self):
        return {
            e["user_id"]: e["full_name"]
            for e in self.engineers()
            if e.get("user_id")
        }

    # --------------------------------------------------------------- réponses

    @staticmethod
    def _dates(item):
        for key in ("created_at", "updated_at", "date_time"):
            if item.get(key):
                item[key] = parse_datetime(item[key])

        return item

    def responses(self):
        r = self.call(
            "GET", f"{settings.RESPONSE_API}/responses/"
        )
        return [self._dates(x) for x in self._json(r)]

    def create_response(self, demand_id, content, recommendation=""):
        r = self.call(
            "POST",
            f"{settings.RESPONSE_API}/responses/",
            json={
                "demand_id": demand_id,
                "content": content,
                "recommendation": recommendation,
            },
        )
        return self._json(r, ok=(201,))

    # ------------------------------------------------------------- rendez-vous

    def _appointment(self, a):
        self._dates(a)

        label, css = APPOINTMENT_STATUS.get(
            a["status"], (a["status"], "")
        )

        a["status_label"], a["status_class"] = label, css
        return a

    def appointments(self):
        me = self.session["user"]["id"]

        r = self.call(
            "GET", f"{settings.APPOINTMENT_API}/appointments/"
        )

        items = [
            a for a in self._json(r)
            if me in (a["farmer_id"], a["engineer_id"])
        ]

        items.sort(key=lambda a: a["date_time"])

        return [self._appointment(a) for a in items]

    def create_appointment(self, demand, date_time, location):
        if timezone.is_naive(date_time):
            date_time = timezone.make_aware(date_time)

        r = self.call(
            "POST",
            f"{settings.APPOINTMENT_API}/appointments/",
            json={
                "demand_id": demand["id"],
                "farmer_id": demand["farmer_id"],
                "engineer_id": self.session["user"]["id"],
                "date_time": date_time.isoformat(),
                "location": location,
                "status": "pending",
            },
        )

        return self._json(r, ok=(201,))

    def set_appointment_status(self, pk, status):
        r = self.call(
            "GET",
            f"{settings.APPOINTMENT_API}/appointments/{pk}/",
        )

        a = self._json(r)

        if self.session["user"]["id"] not in (
            a["farmer_id"], a["engineer_id"]
        ):
            raise ApiError(
                "Ce rendez-vous ne vous concerne pas.", 403
            )

        r = self.call(
            "PATCH",
            f"{settings.APPOINTMENT_API}/appointments/{pk}/",
            json={"status": status},
        )

        return self._json(r)

    # ----------------------------------------------------------- notifications

    def notifications(self):
        r = self.call(
            "GET", f"{settings.NOTIFICATION_API}/notifications/"
        )
        return [self._dates(n) for n in self._json(r)]

    def unread_count(self):
        r = self.call(
            "GET",
            f"{settings.NOTIFICATION_API}/notifications/unread/",
        )
        return len(self._json(r))

    def mark_read(self, pk):
        r = self.call(
            "PATCH",
            f"{settings.NOTIFICATION_API}/notifications/{pk}/mark_as_read/",
        )
        return self._json(r)
