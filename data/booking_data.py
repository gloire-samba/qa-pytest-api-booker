import uuid
from typing import Any

# Identifiants officiels de démonstration de l'API publique Restful-Booker
VALID_AUTH_CREDENTIALS = {
    "username": "admin",
    "password": "password123",
}

INVALID_AUTH_CREDENTIALS = {
    "username": "admin",
    "password": "mauvais_password",
}


def build_booking_payload(
    firstname: str | None = None,
    lastname: str | None = None,
    totalprice: int = 240,
    depositpaid: bool = True,
    checkin: str = "2026-07-10",
    checkout: str = "2026-07-15",
    additionalneeds: str = "Breakfast",
) -> dict[str, Any]:
    """
    Fabrique un payload de réservation unique à chaque appel.
    Les paramètres optionnels permettent de surcharger facilement un champ pour un test précis.
    """
    unique_suffix = uuid.uuid4().hex[:6]

    return {
        "firstname": firstname or f"Gloire-{unique_suffix}",
        "lastname": lastname or f"QA-{unique_suffix}",
        "totalprice": totalprice,
        "depositpaid": depositpaid,
        "bookingdates": {
            "checkin": checkin,
            "checkout": checkout,
        },
        "additionalneeds": additionalneeds,
    }


def build_partial_update_payload() -> dict[str, Any]:
    """Payload minimal pour tester la mise à jour partielle (PATCH)."""
    return {
        "firstname": "UpdatedFirst",
        "totalprice": 399,
    }