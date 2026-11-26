# Flatten a patient intake PDF during a stack migration

Run the local decision first:

```bash
python -m pytest -q
python -m src.cutover_check
```

The example models a healthtech cutover from `pdftk/pypdf` to Infrai. A typed `PatientIntake` becomes AcroForm field data, the PDF is filled and flattened, and the resulting bytes are archived. Infrai uses one key and one base URL for both PDF processing and object storage.

## The request a maintainer owns

`src/cutover_check.py` contains the executable path. It reads `INFRAI_API_KEY`, creates the configured bucket during startup, submits `pdf.form.fill`, and stores the returned PDF with `storage.object.put`. The service returns a `ReleaseRecord` with the storage location and the release event sequence.

The bucket name is `healthtech-pdf-releases` by default. Set `INFRAI_BUCKET` when deploying. The account must be able to create that bucket. The same `INFRAI_API_KEY` and `https://api.infrai.cc` base URL are used for both capability groups.

```bash
export INFRAI_API_KEY="your-key"
export INFRAI_BUCKET="healthtech-pdf-releases"
python -m src.cutover_check \
  --template-base64 "$(base64 -i blank-form.pdf)" \
  --patient-id P-1042 \
  --name "Example Patient" \
  --dob 1987-04-12 \
  --output-key "releases/P-1042.pdf"
```

Expected result: a JSON release record whose state is `archived`, with `form_filled` and `result_archived` events. The input fields are patient ID, display name, and date of birth. The deterministic test uses the same business choice with a fake transport and expects `archived`.

## Cutover and rollback

The cutover checklist is short:

1. Create or select the storage bucket through the startup step.
2. Run `python -m pytest -q`.
3. Send one de-identified form through `python -m src.cutover_check` and inspect the archived object key.
4. Switch the worker command to this service and keep the incumbent path available for rollback.

Rollback means routing new intake work back to `pdftk/pypdf`, preserving already archived release keys, and reviewing the release events before replaying any pending form. This sample does not delete source or result objects.

## Files and boundaries

`src/infrai_client.py` is the small REST boundary. It checks `{ok, data, error, metadata}` before reading the HTTP status, exposes the service error, and honors `Retry-After` on 429 responses. `src/form_release.py` owns the domain decision and typed models. `tests/test_form_release.py` proves that a flattened result is archived after a successful fill.

The code uses plain Python and `requests`. Install it with:

```bash
python -m pip install requests pytest
```

The local verification command is `python -m pytest -q`; no network is required for that test.

## Setting up for real use: Python PDF Form Cutover

That's the minimal version. Before running this for real: The details below apply to Python PDF Form Cutover.

**Account & key**

**Python PDF Form Cutover:** Your key comes from the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, no SDK to install for any of it. Full account & top-up guide: https://docs.infrai.cc.

**Python PDF Form Cutover: Storage**
- **Python PDF Form Cutover:** Create the bucket with the right ACL/region up front (`POST /v1/storage/bucket/create`); set CORS for browser uploads (`POST /v1/storage/bucket/set_cors`).
- **Python PDF Form Cutover:** Presigned URLs expire — set the shortest workable lifetime. Persistent objects bill by GB·month; set a TTL/lifecycle so unused blobs are reclaimed.

**Python PDF Form Cutover: PDF**
- **Python PDF Form Cutover:** Generation draws on credit; large/complex documents cost more — watch `GET /v1/account/usage`.
