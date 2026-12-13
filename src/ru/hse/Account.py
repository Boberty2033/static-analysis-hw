import secrets
from typing import Optional

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse


class Account:
    def __init__(self, login: str) -> None:
        self.storage: Optional[IAccountDataSource] = None
        self.login: str = login
        self._private_key: list[str] = [""] * 256
        self.active_session: Optional[int] = None

        sys_random = secrets.SystemRandom()
        for i in range(len(self._private_key)):
            self._private_key[i] = f"{secrets.randbits(64)} {sys_random.random()}"

    def get_login(self) -> str:
        return self.login

    def get_active_session(self) -> Optional[int]:
        return self.active_session

    def _handle_error_response(
        self,
        response: OperationResponse,
        allow_incorrect_session: bool,
        allow_no_money: bool,
    ) -> Optional[OperationResponse]:
        if response.code == OperationResponse.CONNECTION_ERROR:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if response.code == OperationResponse.NOT_LOGGED:
            return OperationResponse.NOT_LOGGED_RESPONSE
        if allow_incorrect_session and (
            response.code == OperationResponse.INCORRECT_SESSION
        ):
            return OperationResponse.INCORRECT_SESSION_RESPONSE
        if (
            allow_no_money
            and response.code == OperationResponse.NO_MONEY
            and isinstance(response.body, float)
        ):
            return OperationResponse(OperationResponse.NO_MONEY, response.body)
        return None

    def _handle_response(
        self,
        response: OperationResponse,
        allow_incorrect_session: bool = False,
        allow_no_money: bool = False,
    ) -> OperationResponse:
        error_resp = self._handle_error_response(
            response, allow_incorrect_session, allow_no_money
        )
        if error_resp is not None:
            return error_resp
        if response.code == OperationResponse.UNDEFINED_ERROR:
            return response
        if response.code == OperationResponse.SUCCEED and isinstance(
            response.body, float
        ):
            return OperationResponse(OperationResponse.SUCCEED, response.body)
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def withdraw(self, amount: float) -> OperationResponse:
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = self.storage.withdraw(self.login, self.active_session, amount)
        return self._handle_response(
            response, allow_incorrect_session=True, allow_no_money=True
        )

    def deposit(self, amount: float) -> OperationResponse:
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = self.storage.deposit(self.login, self.active_session, amount)
        return self._handle_response(response)

    def get_balance(self) -> OperationResponse:
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = self.storage.get_balance(self.login, self.active_session)
        return self._handle_response(response, allow_incorrect_session=True)

    def init_data_storage(self, accounts_data: IAccountDataSource) -> None:
        self.storage = accounts_data
