from typing import Any

import allure
import pytest

from clients.booker_client import BookerClient
from data.booking_data import build_booking_payload, build_partial_update_payload


@allure.feature("Gestion des erreurs & Sécurité")
@allure.story("Ressource introuvable (404)")
@pytest.mark.negative
@pytest.mark.parametrize(
    "invalid_id",
    [
        pytest.param(999999999, id="id_inexistant_eleve"),
        pytest.param(0, id="id_zero"),
    ],
)
def test_get_nonexistent_booking_returns_404(
    api_client: BookerClient,
    invalid_id: int,
) -> None:
    """Vérifie qu'un GET sur un ID inexistant renvoie proprement 404 Not Found."""
    response = api_client.get_booking(invalid_id)

    with allure.step("Vérifier le statut HTTP 404"):
        assert response.status_code == 404
        assert response.text == "Not Found"


@allure.feature("Gestion des erreurs & Sécurité")
@allure.story("Contrôle d'accès (403 Forbidden)")
@pytest.mark.auth
@pytest.mark.negative
@pytest.mark.parametrize("method", ["PUT", "PATCH", "DELETE"])
@pytest.mark.parametrize(
    "invalid_token",
    [
        pytest.param(None, id="sans_token"),
        pytest.param("token_invalide_123456", id="token_invalide"),
    ],
)
def test_protected_endpoints_reject_unauthorized_requests(
    api_client: BookerClient,
    created_booking: dict[str, Any],
    method: str,
    invalid_token: str | None,
) -> None:
    """
    Matrice de sécurité (3 méthodes x 2 états de token = 6 tests) :
    vérifie qu'aucune opération d'écriture/suppression n'est acceptée sans token valide (HTTP 403).
    """
    booking_id = created_booking["bookingid"]

    if method == "PUT":
        response = api_client.update_booking(booking_id, build_booking_payload(), token=invalid_token)
    elif method == "PATCH":
        response = api_client.partial_update_booking(
            booking_id, build_partial_update_payload(), token=invalid_token
        )
    else:
        response = api_client.delete_booking(booking_id, token=invalid_token)

    with allure.step(f"Vérifier que {method} renvoie bien 403 Forbidden"):
        assert response.status_code == 403
        assert response.text == "Forbidden"


@allure.feature("Gestion des erreurs & Sécurité")
@allure.story("Requête malformée (400 Bad Request)")
@pytest.mark.negative
def test_create_booking_with_malformed_json_returns_400(api_client: BookerClient) -> None:
    """Vérifie que l'API rejette un corps JSON syntaxiquement invalide avec 400 Bad Request."""
    malformed_json = '{"firstname": "Gloire", "totalprice": }'

    response = api_client.create_booking_raw(malformed_json)

    with allure.step("Vérifier le statut HTTP 400 Bad Request"):
        assert response.status_code == 400


@allure.feature("Gestion des erreurs & Sécurité")
@allure.story("Suppression d'une ressource absente (405)")
@pytest.mark.negative
def test_delete_nonexistent_booking_returns_405(
    api_client: BookerClient,
    auth_token: str,
) -> None:
    """
    Vérifie le comportement documenté de Restful-Booker lors d'un DELETE authentifié
    sur un ID qui n'existe pas (HTTP 405 Method Not Allowed).
    """
    response = api_client.delete_booking(999999999, token=auth_token)

    with allure.step("Vérifier le statut HTTP 405"):
        assert response.status_code == 405