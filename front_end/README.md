# AgriConnect – Frontend Django

Frontend Django (templates) de AgriConnect. Le design d'origine est conservé ;
toutes les données passent par les APIs REST des 3 microservices (comme le TP4),
avec authentification JWT (TP5/TP6). Les tokens sont gardés dans la session Django.

## Architecture

| Service            | Dossier backend       | Port |
|--------------------|-----------------------|------|
| Auth (JWT, rôles)  | `auth_service/`       | 8001 |
| Agriculture        | `agriculture_service/`| 8002 |
| Demandes           | `demand_service/`     | 8003 |
| **Ce frontend**    | `agriconnect_web/`    | 8000 |

Fichiers importants :
- `UI_AgriConnect/api.py` : client des 3 APIs (login, refresh du token, CRUD)
- `UI_AgriConnect/decorators.py` : `login_required_jwt` + `role_required` (farmer / engineer)
- `UI_AgriConnect/views.py`, `urls.py` : les pages
- `UI_AgriConnect/templates/agri/` : templates (base, sidebar, pages)
- `static/` : css, js, images d'origine

## Lancement

Backend (une fois, dans chaque service) :

```bash
pip install django djangorestframework djangorestframework-simplejwt django-cors-headers Pillow

cd auth_service        && python manage.py makemigrations accounts   && python manage.py migrate && python manage.py runserver 8001
cd agriculture_service && python manage.py makemigrations agriculture && python manage.py migrate && python manage.py runserver 8002
cd demand_service      && python manage.py makemigrations demands     && python manage.py migrate && python manage.py runserver 8003
```

Frontend :

```bash
pip install -r requirements.txt
python manage.py migrate          # crée seulement la table des sessions
python manage.py runserver 8000
```

Ouvrir http://127.0.0.1:8000/

## Fonctionnement

- Inscription : crée le compte (auth) puis le profil Farmer/Engineer (agriculture).
  L'e-mail sert de nom d'utilisateur.
- Connexion : récupère les JWT, le profil et le rôle ; redirection selon le rôle.
- Agriculteur : tableau de bord, recherche d'ingénieurs, envoi de demande (avec photo), suivi des demandes.
- Ingénieur : tableau de bord, liste des demandes reçues, accepter / refuser.

## Non connecté (pas d'API côté backend)

Recommandations, rendez-vous, notifications (pages d'exemple) et le tableau de bord admin
(utiliser l'admin Django de chaque service).
