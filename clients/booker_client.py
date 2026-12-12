import json
from typing import Any

import allure
import requests


class BookerClient:
    """
    Client HTTP centralisé pour l'API Restful-Booker (équivalent API du Page Object Model).
    Encapsule les endpoints, la session HTTP persistante, les timeouts et le logging Allure.
    """

    def __init__(
        self,
        base_url: str = "https://restful-booker.herokuapp.com",
        timeout: int = 10,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        # requests.Session() réutilise les connexions TCP (keep-alive) et partage les en-têtes communs
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Content-Type": "application/json",
                "Accept": "application/json",
            }
        )

    def _request(
        self,
        method: str,
        endpoint: str,
        token: str | None = None,
        **kwargs: Any,
    ) -> requests.Response:
        """
        Point d'entrée unique de tous les appels HTTP :
        - ajoute automatiquement le cookie d'authentification si un token est fourni
        - applique un timeout systématique
        - enregistre la requête et la réponse comme pièces jointes dans le rapport Allure
        """
        url = f"{self.base_url}{endpoint}"
        headers = dict(kwargs.pop("headers", {}))

        # Restful-Booker attend le token dans l'en-tête Cookie (spécification officielle)
        if token is not None:
            headers["Cookie"] = f"token={token}"

        with allure.step(f"HTTP {method} {endpoint}"):
            if "json" in kwargs and kwargs["json"] is not None:
                allure.attach(
                    json.dumps(kwargs["json"], indent=2, ensure_ascii=False),
                    name="Request Body (JSON)",
                    attachment_type=allure.attachment_type.JSON,
                )
            elif "data" in kwargs and kwargs["data"] is not None:
                allure.attach(
                    str(kwargs["data"]),
                    name="Request Body (Raw)",
                    attachment_type=allure.attachment_type.TEXT,
                )

            response = self.session.request(
                method=method,
                url=url,
                headers=headers,
                timeout=self.timeout,
                **kwargs,
            )

            # Attache la réponse formatée (JSON si valide, texte brut sinon comme "Created" ou "Forbidden")
            try:
                formatted_body = json.dumps(response.json(), indent=2, ensure_ascii=False)
                attachment_type = allure.attachment_type.JSON
            except ValueError:
                formatted_body = response.text
                attachment_type = allure.attachment_type.TEXT

            allure.attach(
                f"Status: {response.status_code}\nElapsed: {response.elapsed.total_seconds():.3f}s\n\n{formatted_body}",
                name=f"Response ({response.status_code})",
                attachment_type=attachment_type,
            )

            return response

    # --- Endpoints métier ---

    def ping(self) -> requests.Response:
        return self._request("GET", "/ping")

    def create_token(self, username: str, password: str) -> requests.Response:
        return self._request(
            "POST",
            "/auth",
            json={"username": username, "password": password},
        )

    def get_bookings(self, params: dict[str, Any] | None = None) -> requests.Response:
        return self._request("GET", "/booking", params=params)

    def get_booking(self, booking_id: int) -> requests.Response:
        return self._request("GET", f"/booking/{booking_id}")

    def create_booking(self, payload: dict[str, Any]) -> requests.Response:
        return self._request("POST", "/booking", json=payload)

    def create_booking_raw(self, raw_body: str) -> requests.Response:
        """Envoie un corps texte brut sur POST /booking (utile pour tester le 400 Bad Request sur JSON malformé)."""
        return self._request("POST", "/booking", data=raw_body)

    def update_booking(
        self,
        booking_id: int,
        payload: dict[str, Any],
        token: str | None = None,
    ) -> requests.Response:
        return self._request("PUT", f"/booking/{booking_id}", json=payload, token=token)

    def partial_update_booking(
        self,
        booking_id: int,
        payload: dict[str, Any],
        token: str | None = None,
    ) -> requests.Response:
        return self._request("PATCH", f"/booking/{booking_id}", json=payload, token=token)

    def delete_booking(
        self,
        booking_id: int,
        token: str | None = None,
    ) -> requests.Response:
        return self._request("DELETE", f"/booking/{booking_id}", token=token)

    def close(self) -> None:
        self.session.close()