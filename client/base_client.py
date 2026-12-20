import json
import logging
from typing import Any, Optional

import allure
import requests

from utils.secrets import mask_secrets

logger = logging.getLogger(__name__)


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

            logger.info("Sending %s request to %s", method.upper(), url)
            response = self.session.request(method=method, url=url, **kwargs)
            logger.info("Received response %s from %s", response.status_code, url)

            self._attach_response(response)

        if raise_for_status and not response.ok:
            raise requests.HTTPError(
                f"{method.upper()} {url} вернул {response.status_code}: {response.text[:500]}",
                response=response,
            )

        return response

    def close(self) -> None:
        self.session.close()

    @classmethod
    def _attach_response(cls, response: requests.Response) -> None:
        name = f"Ответ {response.status_code}"
        try:
            cls._attach_json(name, response.json())
        except ValueError:
            allure.attach(response.text, name=name, attachment_type=allure.attachment_type.TEXT)

    @classmethod
    def _attach_json(cls, name: str, data: Any) -> None:
        allure.attach(
            json.dumps(mask_secrets(data), ensure_ascii=False, indent=2),
            name=name,
            attachment_type=allure.attachment_type.JSON,
        )
