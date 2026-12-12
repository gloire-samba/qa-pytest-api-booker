import allure
import pytest

from clients.booker_client import BookerClient
from data.booking_data import VALID_AUTH_CREDENTIALS
from schemas.booking_schema import AuthErrorResponse, AuthTokenResponse


@allure.feature("Authentification")
@allure.story("Création de token valide")
@pytest.mark.auth
def test_create_token_with_valid_credentials(api_client: BookerClient) -> None:
    """Vérifie qu'un couple username/password valide génère un token conforme au schéma Pydantic."""
    response = api_client.create_token(
        username=VALID_AUTH_CREDENTIALS["username"],
        password=VALID_AUTH_CREDENTIALS["password"],
    )

    with allure.step("Valider le statut 200 et le contrat JSON AuthTokenResponse"):
        assert response.status_code == 200
        parsed = AuthTokenResponse.model_validate(response.json())
        assert len(parsed.token) > 0


@allure.feature("Authentification")
@allure.story("Rejet des identifiants invalides")
@pytest.mark.auth
@pytest.mark.negative
@pytest.mark.parametrize(
    ("username", "password"),
    [
        pytest.param("admin", "mauvais_password", id="mauvais_mot_de_passe"),
        pytest.param("utilisateur_inconnu", "password123", id="mauvais_username"),
        pytest.param("", "", id="identifiants_vides"),
    ],
)
def test_create_token_with_invalid_credentials(
    api_client: BookerClient,
    username: str,
    password: str,
) -> None:
    """
    Test paramétré négatif : vérifie qu'aucun token n'est délivré pour des identifiants invalides.
    Note API : Restful-Booker répond HTTP 200 avec {"reason": "Bad credentials"}.
    """
    response = api_client.create_token(username=username, password=password)

    with allure.step("Vérifier le refus d'authentification et l'absence de token"):
        assert response.status_code == 200
        body = response.json()
        assert "token" not in body
        parsed = AuthErrorResponse.model_validate(body)
        assert parsed.reason == "Bad credentials"