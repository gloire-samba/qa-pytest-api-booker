from typing import Any

import allure
import pytest

from clients.booker_client import BookerClient
from data.booking_data import build_booking_payload, build_partial_update_payload
from schemas.booking_schema import BookingIdItem, BookingPayload, CreateBookingResponse


@allure.feature("Réservations (CRUD)")
@allure.story("Création (POST)")
@pytest.mark.crud
def test_create_booking_and_validate_contract(
    api_client: BookerClient,
    auth_token: str,
) -> None:
    """Crée une réservation, valide strictement son contrat Pydantic puis la nettoie."""
    payload = build_booking_payload(totalprice=350, additionalneeds="Late Checkout")

    response = api_client.create_booking(payload)
    assert response.status_code == 200

    # Validation stricte du contrat JSON (types + absence de champs inattendus + cohérence des dates)
    created = CreateBookingResponse.model_validate(response.json())
    booking_id = created.bookingid

    try:
        with allure.step("Vérifier que les données créées correspondent exactement au payload envoyé"):
            assert booking_id > 0
            assert created.booking.firstname == payload["firstname"]
            assert created.booking.lastname == payload["lastname"]
            assert created.booking.totalprice == payload["totalprice"]
            assert created.booking.depositpaid is payload["depositpaid"]
            assert created.booking.additionalneeds == payload["additionalneeds"]
    finally:
        # Nettoyage garanti même si une assertion ci-dessus échoue
        api_client.delete_booking(booking_id, token=auth_token)


@allure.feature("Réservations (CRUD)")
@allure.story("Lecture par ID (GET)")
@pytest.mark.crud
def test_get_booking_by_id(
    api_client: BookerClient,
    created_booking: dict[str, Any],
) -> None:
    """Récupère une réservation existante via son ID et valide le schéma et les valeurs."""
    booking_id = created_booking["bookingid"]
    expected = created_booking["payload"]

    response = api_client.get_booking(booking_id)

    with allure.step("Vérifier le statut 200, le contrat Pydantic et l'intégrité des champs"):
        assert response.status_code == 200
        booking = BookingPayload.model_validate(response.json())
        assert booking.firstname == expected["firstname"]
        assert booking.lastname == expected["lastname"]
        assert booking.totalprice == expected["totalprice"]
        assert str(booking.bookingdates.checkin) == expected["bookingdates"]["checkin"]
        assert str(booking.bookingdates.checkout) == expected["bookingdates"]["checkout"]


@allure.feature("Réservations (CRUD)")
@allure.story("Filtrage par paramètres de requête (GET)")
@pytest.mark.crud
def test_filter_bookings_by_name(
    api_client: BookerClient,
    created_booking: dict[str, Any],
) -> None:
    """Vérifie que le filtrage GET /booking?firstname=...&lastname=... retrouve la réservation cible."""
    booking_id = created_booking["bookingid"]
    payload = created_booking["payload"]

    response = api_client.get_bookings(
        params={
            "firstname": payload["firstname"],
            "lastname": payload["lastname"],
        }
    )

    with allure.step("Vérifier que l'ID créé apparaît bien dans la liste filtrée"):
        assert response.status_code == 200
        results = [BookingIdItem.model_validate(item) for item in response.json()]
        returned_ids = [item.bookingid for item in results]
        assert booking_id in returned_ids


@allure.feature("Réservations (CRUD)")
@allure.story("Mise à jour complète (PUT)")
@pytest.mark.crud
def test_full_update_booking_put(
    api_client: BookerClient,
    auth_token: str,
    created_booking: dict[str, Any],
) -> None:
    """Met à jour intégralement une réservation avec PUT puis vérifie la persistance via GET."""
    booking_id = created_booking["bookingid"]
    updated_payload = build_booking_payload(
        firstname="FullUpdate",
        lastname="Verified",
        totalprice=510,
        depositpaid=False,
        checkin="2026-09-01",
        checkout="2026-09-10",
        additionalneeds="Airport Shuttle",
    )

    response = api_client.update_booking(booking_id, updated_payload, token=auth_token)

    with allure.step("Valider la réponse du PUT (200 + schéma + nouvelles valeurs)"):
        assert response.status_code == 200
        updated = BookingPayload.model_validate(response.json())
        assert updated.firstname == "FullUpdate"
        assert updated.totalprice == 510
        assert updated.depositpaid is False

    with allure.step("Re-lire la ressource via GET pour prouver la persistance côté serveur"):
        get_response = api_client.get_booking(booking_id)
        assert get_response.status_code == 200
        persisted = BookingPayload.model_validate(get_response.json())
        assert persisted == updated


@allure.feature("Réservations (CRUD)")
@allure.story("Mise à jour partielle (PATCH)")
@pytest.mark.crud
def test_partial_update_booking_patch(
    api_client: BookerClient,
    auth_token: str,
    created_booking: dict[str, Any],
) -> None:
    """
    Met à jour uniquement firstname et totalprice via PATCH.
    Vérifie que les champs ciblés changent ET que les autres champs restent intacts.
    """
    booking_id = created_booking["bookingid"]
    original_payload = created_booking["payload"]
    patch_payload = build_partial_update_payload()

    response = api_client.partial_update_booking(booking_id, patch_payload, token=auth_token)

    with allure.step("Vérifier les champs modifiés et la préservation des champs non touchés"):
        assert response.status_code == 200
        patched = BookingPayload.model_validate(response.json())

        # Champs mis à jour par le PATCH
        assert patched.firstname == patch_payload["firstname"]
        assert patched.totalprice == patch_payload["totalprice"]

        # Champs qui doivent être restés strictement identiques à l'original
        assert patched.lastname == original_payload["lastname"]
        assert patched.depositpaid is original_payload["depositpaid"]
        assert patched.additionalneeds == original_payload["additionalneeds"]


@allure.feature("Réservations (CRUD)")
@allure.story("Suppression (DELETE)")
@pytest.mark.crud
def test_delete_booking_and_confirm_not_found(
    api_client: BookerClient,
    auth_token: str,
    created_booking: dict[str, Any],
) -> None:
    """Supprime une réservation (201) puis confirme via GET qu'elle n'existe plus (404)."""
    booking_id = created_booking["bookingid"]

    with allure.step("Supprimer la réservation avec un token valide"):
        delete_response = api_client.delete_booking(booking_id, token=auth_token)
        # Spécification Restful-Booker : DELETE valide renvoie 201 Created
        assert delete_response.status_code == 201
        assert delete_response.text == "Created"

    with allure.step("Vérifier via GET que la ressource supprimée renvoie bien 404 Not Found"):
        get_response = api_client.get_booking(booking_id)
        assert get_response.status_code == 404