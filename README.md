# QA Automation API — Pytest, Pydantic, Allure & Postman/Newman

[![API QA Automation](https://github.com/gloire-samba/qa-pytest-api-booker/actions/workflows/api-tests.yml/badge.svg)](https://github.com/gloire-samba/qa-pytest-api-booker/actions/workflows/api-tests.yml)

Suite automatisée de tests d'API REST et de validation de contrats ciblant [Restful-Booker](https://restful-booker.herokuapp.com).

Ce dépôt combine deux standards complémentaires attendus en QA Automation :
1. **Un framework Python modulaire** (**Pytest + Requests + Pydantic + Allure**) pour le *Contract Testing*, la paramétrisation et la gestion fine des prérequis/nettoyages.
2. **Une collection Postman industrialisée en CLI** (**Newman + `htmlextra`**) versionnée et exécutée automatiquement en CI/CD.

---

## Points clés d'architecture QA

* **Pattern API Client (`clients/booker_client.py`)** : encapsulation complète des endpoints, réutilisation de connexion TCP via `requests.Session()`, timeouts systématiques et attachement automatique de chaque requête/réponse HTTP dans le rapport Allure.
* **Validation stricte des contrats JSON (`schemas/booking_schema.py`)** : modèles **Pydantic v2** configurés avec `ConfigDict(extra="forbid")`, types stricts (`StrictStr`, `StrictInt`, `StrictBool`) et validateurs métier (cohérence `checkout >= checkin`).
* **Fixtures Setup / Teardown (`tests/conftest.py`)** : token d'authentification partagé au niveau `session` et création/suppression automatique de réservations isolées via `yield` (nettoyage garanti même en cas d'échec).
* **Data-Driven Testing (`@pytest.mark.parametrize`)** : matrice de sécurité testant systématiquement `PUT`, `PATCH` et `DELETE` sans token et avec token invalide (`403 Forbidden`), ainsi que les cas limites (`400`, `404`, `405`).
* **Chaînage dynamique Postman / Newman (`postman/`)** : séparation *Collection* / *Environment*, génération de données en *Pre-request Script*, propagation automatique du `auth_token` et du `booking_id` sur 8 requêtes chaînées.
* **CI/CD GitHub Actions** : deux jobs parallèles (**Pytest + rapport Allure `--single-file`** et **Newman + rapport `htmlextra`**) avec archivage systématique des rapports en artefacts.

---

## Structure du projet

```text
qa-pytest-api-booker/
├── .github/workflows/
│   └── api-tests.yml                        # Pipeline CI/CD (Pytest/Allure + Newman HTML)
├── clients/
│   └── booker_client.py                     # Client HTTP centralisé + pièces jointes Allure
├── data/
│   └── booking_data.py                      # Fabriques de payloads uniques et jeux d'identifiants
├── postman/
│   ├── package.json                         # Dépendances et script d'exécution Newman
│   ├── restful_booker.postman_collection.json
│   └── restful_booker.postman_environment.json
├── schemas/
│   └── booking_schema.py                    # Contrats JSON stricts Pydantic v2
├── tests/
│   ├── conftest.py                          # Fixtures session (client, token) et teardown (yield)
│   ├── test_healthcheck.py                  # Smoke tests (/ping, liste GET /booking)
│   ├── test_auth.py                         # Auth valide et matrice d'identifiants rejetés
│   ├── test_booking_crud.py                 # Cycle CRUD complet + persistance + non-écrasement PATCH
│   └── test_booking_negative.py             # Erreurs 400, 403 (matrice 3x2), 404 et 405
├── pytest.ini                               # Configuration Pytest, marqueurs et collecte Allure
└── requirements.txt