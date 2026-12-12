import allure
import pytest

from clients.booker_client import BookerClient
from schemas.booking_schema import BookingIdItem


@allure.feature("Disponibilité API")
@allure.story("HealthCheck")
@pytest.mark.smoke
def test_api_healthcheck_ping(api_client: BookerClient) -> None:
    """Smoke Test : vérifie que le endpoint /ping répond 201 Created dans le SLA."""
    response = api_client.ping()

    with allure.step("Vérifier le statut 201, le corps 'Created' et la latence < 3s"):
        assert response.status_code == 201
        assert response.text == "Created"
        assert response.elapsed.total_seconds() < 3.0


@allure.feature("Disponibilité API")
@allure.story("Liste des réservations")
@pytest.mark.smoke
def test_get_all_bookings_returns_valid_contract(api_client: BookerClient) -> None:
    """Smoke + Contract Test : vérifie que GET /booking retourne une liste d'IDs conformes au schéma."""
    response = api_client.get_bookings()

    with allure.step("Vérifier le code 200 et valider le contrat Pydantic des premiers résultats"):
        assert response.status_code == 200
        items = response.json()
        assert isinstance(items, list) and len(items) > 0

        # Validation stricte du contrat sur un échantillon des 5 premiers éléments
        for item in items[:5]:
            BookingIdItem.model_validate(item)