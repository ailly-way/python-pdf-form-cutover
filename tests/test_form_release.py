import base64

from src.form_release import PatientIntake, release_form


class FakeClient:
    def __init__(self):
        self.calls = []

    def create_bucket(self, name):
        self.calls.append(("bucket", name))
        return {"ok": True}

    def fill_form(self, pdf, fields, flatten):
        self.calls.append(("fill", fields, flatten))
        return {"ok": True, "data": {"pdf_base64": base64.b64encode(b"flattened").decode()}}

    def put_object(self, bucket, key, data):
        self.calls.append(("put", bucket, key, data))
        return {"ok": True}


def test_flattened_form_is_archived_after_fill():
    client = FakeClient()
    record = release_form(client, PatientIntake("P-1", "Ada", "1987-04-12"), "template", "forms", "P-1.pdf")
    assert record.state == "archived"
    assert record.events == ("form_filled", "result_archived")
    assert client.calls[1][2] is True
    assert client.calls[2][-1] == b"flattened"
