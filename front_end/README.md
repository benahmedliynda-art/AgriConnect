# AgriConnect – Frontend Django

Frontend Django (templates) d'AgriConnect, branché sur les microservices de la
branche `integration-backend`. Les pages ne parlent qu'aux APIs REST, avec
authentification JWT. Les tokens sont gardés dans la session Django.

## Services utilisés

Mêmes ports que dans `consul/*.json` de la branche `integration-backend`.

| Service | Dossier | Port | Utilisé pour |
|---|---|---|---|
| Auth | `auth_service/` | 8000 | inscription, connexion, rôles |
| Agriculture | `agriculture_service/` | 8001 | profils agriculteur / ingénieur, spécialités |
| Réponses | `response_service/` | 8002 | réponse de l'ingénieur à une demande |
| Rendez-vous | `appointment_service/` | 8003 | proposer, confirmer, annuler un rendez-vous |
| Notifications | `notification_service/` | 8004 | notifications (reçues via RabbitMQ) |
| Demandes | `demand_service/` | 8005 | demandes des agriculteurs |
| **Ce frontend** | `front_end/` | **8080** | |

Les URLs peuvent être changées avec les variables d'environnement `AUTH_API`,
`AGRI_API`, `RESPONSE_API`, `APPOINTMENT_API`, `NOTIFICATION_API`, `DEMAND_API`.

## Lancement

Prérequis côté backend (branche `integration-backend`) :
- **Consul** sur le port 8500 avec les services de `consul/*.json` (le service
  réponses l'utilise pour trouver le service demandes) ;
- **RabbitMQ** sur le port 5672 ;
- la variable `INTERNAL_SERVICE_TOKEN`, **la même** pour `auth_service` et
  `demand_service` (sinon la création d'une demande échoue).

```bash
pip install django djangorestframework djangorestframework-simplejwt django-cors-headers Pillow requests pika

# dans chaque service : python manage.py migrate, puis
auth_service:          python manage.py runserver 8000
agriculture_service:   python manage.py runserver 8001
response_service:      python manage.py runserver 8002
appointment_service:   python manage.py runserver 8003
notification_service:  python manage.py runserver 8004
                       python manage.py consume_notifications   # 2e terminal
demand_service:        python manage.py runserver 8005

# frontend
cd front_end && python manage.py migrate && python manage.py runserver 8080
```

Ouvrir http://127.0.0.1:8080/

## Fonctionnement

- **Inscription** : crée le compte (auth), puis le profil Farmer/Engineer
  (agriculture, avec un JWT). L'e-mail sert de nom d'utilisateur.
- **Agriculteur** : recherche d'ingénieurs, envoi de demande (avec photo), suivi
  des demandes, rendez-vous (confirmer / annuler), notifications, recommandations
  (les réponses reçues).
- **Ingénieur** : demandes reçues (accepter / refuser) ; pour une demande acceptée :
  **Répondre** (response_service → RabbitMQ → notification à l'agriculteur) et
  **Rendez-vous** (appointment_service) ; page « Recommandations » = ses réponses.

Le service réponses ne montre pas les réponses aux agriculteurs : ils les
reçoivent par notification.

## Fichiers importants

- `UI_AgriConnect/api.py` : client des APIs (login, refresh du token, appels aux services)
- `UI_AgriConnect/decorators.py` : `login_required_jwt` + `role_required`
- `UI_AgriConnect/views.py`, `urls.py` : les pages
- `UI_AgriConnect/templates/agri/` : templates
- `static/` : css, js, images
