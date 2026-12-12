"""Crée des ingénieurs de démonstration dans tous les services.

    python manage.py seed_demo

Chaque ingénieur reçoit : un compte (auth_service), un profil avec photo
(agriculture_service) et ses spécialités. On peut relancer la commande sans
risque : ce qui existe déjà est ignoré.
"""
from pathlib import Path

import requests
from django.conf import settings
from django.core.management.base import BaseCommand

PASSWORD = "Agri2026!"
PHOTOS = Path(__file__).resolve().parent / "seed_photos"

ENGINEERS = [
    {"name": "Amina Khelifi", "email": "amina.khelifi@agriconnect.test", "phone": "0555 10 20 30",
     "address": "Blida", "photo": "amina.jpg",
     "specialties": [("Irrigation", "Goutte-à-goutte, aspersion, gestion de l'eau"), ("Serres", "Cultures sous abri")]},
    {"name": "Yasmine Saadi", "email": "yasmine.saadi@agriconnect.test", "phone": "0555 11 22 33",
     "address": "Tipaza", "photo": "yasmine.jpg",
     "specialties": [("Maraîchage", "Légumes de plein champ"), ("Maladies des plantes", "Diagnostic et traitement")]},
    {"name": "Karim Haddad", "email": "karim.haddad@agriconnect.test", "phone": "0661 20 30 40",
     "address": "Sétif", "photo": None,
     "specialties": [("Grandes cultures", "Céréales et fourrages"), ("Sols", "Fertilisation et travail du sol")]},
    {"name": "Nadir Bouzid", "email": "nadir.bouzid@agriconnect.test", "phone": "0661 21 31 41",
     "address": "Biskra", "photo": None,
     "specialties": [("Arboriculture", "Palmiers dattiers et arbres fruitiers")]},
    {"name": "Sara Meziane", "email": "sara.meziane@agriconnect.test", "phone": "0770 30 40 50",
     "address": "Médéa", "photo": None,
     "specialties": [("Sols", "Analyse et amendement des sols")]},
    {"name": "Riad Ferhat", "email": "riad.ferhat@agriconnect.test", "phone": "0770 31 41 51",
     "address": "Mostaganem", "photo": None,
     "specialties": [("Protection des cultures", "Ravageurs et traitements raisonnés")]},
]


class Command(BaseCommand):
    help = "Crée des ingénieurs de démonstration (compte + profil + photo + spécialités)."

    def handle(self, *args, **options):
        auth, agri = settings.AUTH_API, settings.AGRI_API
        created = 0
        for e in ENGINEERS:
            # 1. Compte (on ignore l'erreur s'il existe déjà)
            requests.post(f"{auth}/register/", timeout=10, json={
                "username": e["email"], "email": e["email"], "password": PASSWORD, "role": "engineer"})
            r = requests.post(f"{auth}/login/", timeout=10, json={"username": e["email"], "password": PASSWORD})
            if r.status_code != 200:
                self.stderr.write(f"✗ {e['name']} : connexion impossible ({r.status_code}) {r.text[:200]}")
                continue
            h = {"Authorization": f"Bearer {r.json()['access']}"}
            user_id = requests.get(f"{auth}/profile/", headers=h, timeout=10).json()["id"]

            # 2. Profil ingénieur (avec photo)
            existing = [x for x in requests.get(f"{agri}/engineers/", headers=h, timeout=10).json()
                        if x.get("user_id") == user_id]
            if existing:
                self.stdout.write(f"• {e['name']} existe déjà, ignoré")
                continue
            data = {"user_id": user_id, "full_name": e["name"], "phone": e["phone"], "address": e["address"]}
            files = {"photo": open(PHOTOS / e["photo"], "rb")} if e["photo"] else None
            r = requests.post(f"{agri}/engineers/", headers=h, data=data, files=files, timeout=20)
            if files:
                files["photo"].close()
            if r.status_code != 201:
                self.stderr.write(f"✗ {e['name']} : profil non créé ({r.status_code}) {r.text[:200]}")
                continue
            eng_id = r.json()["id"]

            # 3. Spécialités
            for name, desc in e["specialties"]:
                requests.post(f"{agri}/specialties/", headers=h, timeout=10,
                              json={"engineer": eng_id, "name": name, "description": desc})
            created += 1
            self.stdout.write(self.style.SUCCESS(f"✓ {e['name']} ({e['address']})"))

        self.stdout.write(f"\n{created} ingénieur(s) créé(s). Mot de passe de tous les comptes : {PASSWORD}")
