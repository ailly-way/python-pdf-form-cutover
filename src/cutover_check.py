import argparse
import json

from .form_release import PatientIntake, release_form
from .infrai_client import InfraiClient


def main() -> None:
    parser = argparse.ArgumentParser(description="Fill, flatten, and archive one intake form")
    parser.add_argument("--template-base64", required=True)
    parser.add_argument("--patient-id", required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--dob", required=True)
    parser.add_argument("--output-key", required=True)
    parser.add_argument("--bucket", default="healthtech-pdf-releases")
    args = parser.parse_args()
    intake = PatientIntake(args.patient_id, args.name, args.dob)
    record = release_form(InfraiClient(), intake, args.template_base64, args.bucket, args.output_key)
    print(json.dumps(record.__dict__, sort_keys=True))


if __name__ == "__main__":
    main()
