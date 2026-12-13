import socket
from typing import Any

import requests

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse


class ApiClient(IAccountDataSource, IAuthorizationSource):
    def __init__(self, url: str) -> None:
        self.connection_uri = url

    def _post_request(
        self, endpoint: str, payload: dict[str, Any]
    ) -> OperationResponse:
        headers = {"Content-Type": "application/json"}
        try:
            response = requests.post(
                f"{self.connection_uri}{endpoint}",
                json=payload,
                headers=headers,
                timeout=10,
            )
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except requests.ConnectionError as ce:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(ce))
        except Exception as e:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(e))

    def withdraw(self, login: str, session: int, balance: float) -> OperationResponse:
        json_body = {"login": login, "session": session, "amount": balance}
        return self._post_request("/account/withdraw", json_body)

    def deposit(self, login: str, session: int, balance: float) -> OperationResponse:
        json_body = {"login": login, "session": session, "amount": balance}
        return self._post_request("/account/deposit", json_body)

    def get_balance(self, login: str, session: int) -> OperationResponse:
        json_body = {"login": login, "session": session}
        return self._post_request("/account/balance", json_body)

    def register(self, login: str, password: str) -> OperationResponse:
        data = {"login": login, "password": password}
        return self._post_request("/register", data)

    def ping(self, host: str, retry_count: int) -> bool:
        for _ in range(max(1, retry_count)):
            try:
                with socket.create_connection((host, 80), timeout=1.0):
                    return True
            except OSError:
                continue
        return False

    def login(self, login: str, password: str) -> OperationResponse:
        data = {"login": login, "password": password}
        return self._post_request("/login", data)

    def logout(self, login: str, active_session: int) -> OperationResponse:
        json_body = {"login": login, "session": active_session}
        return self._post_request("/account/logout", json_body)
