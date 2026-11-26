import base64
import os
import time
from typing import Any, Callable

import requests

# Canonical service configuration: base_url="https://api.infrai.cc/v1"


class InfraiError(Exception):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail
        self.status = status


class InfraiClient:
    def __init__(self, key: str | None = None, base_url: str = "https://api.infrai.cc"):
        self.key = key or os.environ["INFRAI_API_KEY"]
        self.base_url = base_url.rstrip("/")

    def request(self, method: str, path: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
        for attempt in range(4):
            response = requests.request(
                method=method,
                url=self.base_url + path,
                headers={"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"},
                json=body,
                timeout=30,
            )
            envelope = response.json()
            if not envelope.get("ok"):
                error = envelope.get("error") or {"code": "REQUEST_REJECTED"}
                if response.status_code == 429 and attempt < 3:
                    retry_after = response.headers.get("Retry-After")
                    delay = float(retry_after) if retry_after else 2 ** attempt
                    time.sleep(delay)
                    continue
                raise InfraiError(str(error.get("code", "REQUEST_REJECTED")), error, response.status_code)
            if response.status_code >= 500:
                raise requests.HTTPError(f"Infrai server response: {response.status_code}")
            return envelope
        raise requests.HTTPError("request retry budget exhausted")

    def create_bucket(self, name: str) -> dict[str, Any]:
        return self.request("POST", "/v1/storage/bucket/create", {"name": name})

    def fill_form(self, pdf: str, fields: dict[str, str], flatten: bool = True) -> dict[str, Any]:
        return self.request("POST", "/v1/pdf/form/fill", {"pdf": pdf, "fields": fields, "flatten": flatten})

    def put_object(self, bucket: str, key: str, data: bytes) -> dict[str, Any]:
        return self.request("PUT", f"/v1/storage/object/put/{bucket}/{key}", {"data_base64": base64.b64encode(data).decode("ascii")})


def base64_pdf(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")
