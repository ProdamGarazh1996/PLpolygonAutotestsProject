import json
import time
from http import HTTPStatus
from typing import Any, Optional

import allure
import requests

from config.logger import get_logger, shorten
from utils.secrets import mask_secrets

logger = get_logger("http")

MAX_ATTACHMENT_LENGTH = 200_000


class BaseClient:
    def __init__(
            self,
            base_url: str,
            timeout: int = 10,
            token: Optional[str] = None,
    ):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/json",
            "Content-Type": "application/json",
        })

        if token:
            self.set_token(token)

    def set_token(self, token: str) -> None:
        self.session.headers["Authorization"] = f"Bearer {token}"

    def request(
            self,
            method: str,
            endpoint: str,
            raise_for_status: bool = True,
            **kwargs: Any,
    ) -> requests.Response:
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        kwargs.setdefault("timeout", self.timeout)

        with allure.step(f"{method.upper()} {endpoint}"):
            if "json" in kwargs:
                self._attach_json("Тело запроса", kwargs["json"])

            logger.info("→ %s %s", method.upper(), url)
            if "json" in kwargs:
                logger.debug("Тело запроса: %s", shorten(self._to_text(kwargs["json"])))

            start = time.perf_counter()
            try:
                response = self.session.request(method=method, url=url, **kwargs)
            except requests.RequestException as error:
                logger.exception("Ошибка выполнения запроса %s %s: %s", method.upper(), url, error)
                raise
            elapsed_ms = (time.perf_counter() - start) * 1000

            logger.info("← %s %s (%d мс)", response.status_code, self._reason(response), elapsed_ms)
            logger.debug("Тело ответа: %s", shorten(self._response_text(response)))
            self._attach_response(response)

        if raise_for_status and not response.ok:
            logger.warning(
                "%s %s завершился статусом %s, ожидался успешный ответ",
                method.upper(), url, response.status_code,
            )
            raise requests.HTTPError(
                f"{method.upper()} {url} вернул {response.status_code}: {response.text[:500]}",
                response=response,
            )

        return response

    def close(self) -> None:
        self.session.close()

    @staticmethod
    def _reason(response: requests.Response) -> str:
        if response.reason:
            return response.reason
        try:
            return HTTPStatus(response.status_code).phrase
        except ValueError:
            return ""

    @staticmethod
    def _to_text(data: Any) -> str:
        return json.dumps(mask_secrets(data), ensure_ascii=False, default=str)

    @classmethod
    def _response_text(cls, response: requests.Response) -> str:
        try:
            return cls._to_text(response.json())
        except ValueError:
            return response.text

    @classmethod
    def _attach_response(cls, response: requests.Response) -> None:
        name = f"Ответ {response.status_code}"
        try:
            cls._attach_json(name, response.json())
        except ValueError:
            allure.attach(response.text, name=name, attachment_type=allure.attachment_type.TEXT)

    @classmethod
    def _attach_json(cls, name: str, data: Any) -> None:
        body = json.dumps(mask_secrets(data), ensure_ascii=False, indent=2, default=str)
        if len(body) > MAX_ATTACHMENT_LENGTH:
            allure.attach(
                f"{body[:MAX_ATTACHMENT_LENGTH]}\n... ответ обрезан, полный размер {len(body)} символов",
                name=name,
                attachment_type=allure.attachment_type.TEXT,
            )
            return
        allure.attach(body, name=name, attachment_type=allure.attachment_type.JSON)
