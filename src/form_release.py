from dataclasses import dataclass
from typing import Any

from .infrai_client import InfraiClient


@dataclass(frozen=True)
class PatientIntake:
    patient_id: str
    display_name: str
    date_of_birth: str

    def fields(self) -> dict[str, str]:
        return {"patient_id": self.patient_id, "display_name": self.display_name, "date_of_birth": self.date_of_birth}


@dataclass(frozen=True)
class ReleaseRecord:
    state: str
    object_key: str
    events: tuple[str, ...]


def release_form(client: InfraiClient, intake: PatientIntake, template_base64: str, bucket: str, object_key: str) -> ReleaseRecord:
    client.create_bucket(bucket)
    filled = client.fill_form(template_base64, intake.fields(), flatten=True)
    data = filled.get("data") or {}
    result_base64 = data.get("pdf_base64") or data.get("data_base64")
    if not isinstance(result_base64, str):
        raise ValueError("fill response did not include PDF data")
    import base64
    client.put_object(bucket, object_key, base64.b64decode(result_base64))
    return ReleaseRecord("archived", object_key, ("form_filled", "result_archived"))
