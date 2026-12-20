from typing import Any

SECRET_KEYS = {"password", "access_token", "token"}


def mask_secrets(data: Any) -> Any:
    if isinstance(data, dict):
        return {key: "***" if key in SECRET_KEYS else mask_secrets(value) for key, value in data.items()}
    if isinstance(data, list):
        return [mask_secrets(item) for item in data]
    return data
