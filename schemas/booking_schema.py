from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, StrictBool, StrictInt, StrictStr, model_validator


class AuthTokenResponse(BaseModel):
    """Contrat JSON attendu en réponse d'un POST /auth valide."""

    # extra="forbid" fait échouer le test si l'API renvoie un champ inattendu non documenté
    model_config = ConfigDict(extra="forbid")

    token: StrictStr


class AuthErrorResponse(BaseModel):
    """Contrat JSON renvoyé par Restful-Booker lorsque les identifiants sont rejetés."""

    model_config = ConfigDict(extra="forbid")

    reason: StrictStr


class BookingDates(BaseModel):
    """Contrat des dates de séjour (format ISO YYYY-MM-DD)."""

    model_config = ConfigDict(extra="forbid")

    checkin: date
    checkout: date

    @model_validator(mode="after")
    def validate_date_order(self) -> "BookingDates":
        """Vérifie la règle métier : la date de départ ne peut pas précéder la date d'arrivée."""
        if self.checkout < self.checkin:
            raise ValueError(
                f"Incohérence métier : checkout ({self.checkout}) < checkin ({self.checkin})"
            )
        return self


class BookingPayload(BaseModel):
    """
    Contrat JSON complet d'une réservation (utilisé pour GET /booking/{id}, PUT et PATCH).
    StrictInt rejette même les booléens et les chaînes numériques ("150").
    """

    model_config = ConfigDict(extra="forbid")

    firstname: StrictStr
    lastname: StrictStr
    totalprice: StrictInt
    depositpaid: StrictBool
    bookingdates: BookingDates
    # Champ optionnel dans la spécification de Restful-Booker
    additionalneeds: Optional[StrictStr] = None


class CreateBookingResponse(BaseModel):
    """Contrat JSON renvoyé par POST /booking (l'ID généré + l'objet réservation)."""

    model_config = ConfigDict(extra="forbid")

    bookingid: StrictInt
    booking: BookingPayload


class BookingIdItem(BaseModel):
    """Contrat d'un élément de la liste retournée par GET /booking."""

    model_config = ConfigDict(extra="forbid")

    bookingid: StrictInt