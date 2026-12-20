from client.base_client import BaseClient


class AuthClient(BaseClient):

    def login(self, username: str, password: str) -> str:
        response = self.request("POST", "/login", json={"username": username, "password": password})
        data = response.json()
        token = data.get("access_token") or data.get("token")
        if not token:
            raise ValueError(f"В ответе POST /login нет токена, поля ответа: {list(data)}")
        return token
