from collections.abc import Generator
from typing import Any

import pytest

from clients.booker_client import BookerClient
from data.booking_data import VALID_AUTH_CREDENTIALS, build_booking_payload
from schemas.booking_schema import AuthTokenResponse, CreateBookingResponse


@pytest.fixture(scope="session")
def api_client() -> Generator[BookerClient, None, None]:
    """
    Fixture partagée sur toute la session de tests :
    instancie un unique BookerClient et ferme proprement sa session HTTP à la fin.
    """
    client = BookerClient()
    yield client
    client.close()


@pytest.fixture(scope="session")
def auth_token(api_client: BookerClient) -> str:
    """
    Récupère et valide un token d'authentification une seule fois pour toute la suite.
    Évite de répéter un appel POST /auth avant chaque test PUT / PATCH / DELETE.
    """
    response = api_client.create_token(
        username=VALID_AUTH_CREDENTIALS["username"],
        password=VALID_AUTH_CREDENTIALS["password"],
    )
    assert response.status_code == 200, f"Échec auth setup : {response.status_code} - {response.text}"

    parsed = AuthTokenResponse.model_validate(response.json())
    return parsed.token


@pytest.fixture
def created_booking(
    api_client: BookerClient,
    auth_token: str,
) -> Generator[dict[str, Any], None, None]:
    """
    Fixture Setup / Teardown (portée par test) :
    1. Crée une réservation isolée avant le test et valide son contrat Pydantic.
    2. Fournit l'ID et le payload au test via 'yield'.
    3. Supprime automatiquement la réservation après le test (même en cas d'échec).
    """
    payload = build_booking_payload()
    response = api_client.create_booking(payload)
    assert response.status_code == 200, f"Échec création setup : {response.status_code} - {response.text}"

    created = CreateBookingResponse.model_validate(response.json())

    # Passage de la main au test
    yield {
        "bookingid": created.bookingid,
        "payload": payload,
    }

    # TEARDOWN garanti : nettoyage de la ressource créée
    # On tolère 201 (supprimé ici) ou 405 (déjà supprimé par un test DELETE)
    api_client.delete_booking(created.bookingid, token=auth_token)