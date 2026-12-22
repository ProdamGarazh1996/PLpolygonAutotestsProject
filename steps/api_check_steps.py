import json
from http import HTTPStatus
from typing import Any

import allure
import requests
from jsonschema import Draft202012Validator

MAX_SCHEMA_ERRORS = 20


class ApiCheckSteps:

    @staticmethod
    def check_status_code(response: requests.Response, expected_status: int) -> None:
        expected = ApiCheckSteps._status_text(expected_status)
        with allure.step(f"Проверить статус-код: {expected}"):
            assert response.status_code == expected_status, (
                f"{ApiCheckSteps._request_text(response)}: ожидался статус {expected}, "
                f"получен {ApiCheckSteps._status_text(response.status_code)}. "
                f"Тело ответа: {response.text[:500]}"
            )

    @staticmethod
    @allure.step("Проверить заголовок Content-Type: application/json")
    def check_json_content_type(response: requests.Response) -> None:
        content_type = response.headers.get("Content-Type", "")
        assert content_type.startswith("application/json"), (
            f"{ApiCheckSteps._request_text(response)}: заголовок Content-Type равен '{content_type}', "
            "ожидался application/json"
        )

    @staticmethod
    @allure.step("Проверить, что тело ответа пустое")
    def check_empty_body(response: requests.Response) -> None:
        assert not response.content, (
            f"{ApiCheckSteps._request_text(response)}: ожидалось пустое тело ответа, "
            f"получено: {response.text[:500]}"
        )

    @staticmethod
    def check_json_schema(data: Any, schema: dict, schema_name: str) -> None:
        with allure.step(f"Проверить структуру ответа по JSON Schema «{schema_name}»"):
            allure.attach(
                json.dumps(schema, ensure_ascii=False, indent=2),
                name=f"JSON Schema «{schema_name}»",
                attachment_type=allure.attachment_type.JSON,
            )
            errors = sorted(
                Draft202012Validator(schema).iter_errors(data),
                key=lambda error: [str(part) for part in error.absolute_path],
            )
            details = "\n".join(
                f"  - {ApiCheckSteps._json_path(error.absolute_path)}: {error.message}"
                for error in errors[:MAX_SCHEMA_ERRORS]
            )
            if len(errors) > MAX_SCHEMA_ERRORS:
                details += f"\n  ... и ещё {len(errors) - MAX_SCHEMA_ERRORS} ошибок"
            assert not errors, (
                f"Ответ не соответствует JSON Schema «{schema_name}», ошибок: {len(errors)}\n{details}"
            )

    @staticmethod
    def _json_path(path) -> str:
        result = ""
        for part in path:
            result += f"[{part}]" if isinstance(part, int) else f".{part}"
        return result.lstrip(".") or "<корень ответа>"

    @staticmethod
    def _request_text(response: requests.Response) -> str:
        return f"{response.request.method} {response.request.url}"

    @staticmethod
    def _status_text(status: int) -> str:
        try:
            return f"{int(status)} {HTTPStatus(status).phrase}"
        except ValueError:
            return str(status)
