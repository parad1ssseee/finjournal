from pathlib import Path

import pytest
import yaml
from openapi_spec_validator import validate

from finjournal.api import schemas
from finjournal.api.routes import api

pytestmark = pytest.mark.contract


def test_contract():
    spec = yaml.safe_load(Path("docs/lab-04/api/lab-04-openapi.yaml").read_text(encoding="utf8"))
    validate(spec)
    assert {(r.path, next(iter(r.methods)).lower()) for r in api.routes} == {
        (p, m) for p, methods in spec["paths"].items() for m in methods
    }
    for path in spec["paths"].values():
        for op in path.values():
            if "requestBody" in op:
                assert op["requestBody"]["content"]["application/json"]["example"]
            else:
                assert all("example" in p for p in op["parameters"])
            for status, r in op["responses"].items():
                if status.startswith("2"):
                    body = r["content"]["application/json"]
                    getattr(schemas, body["schema"]["$ref"].split("/")[-1]).model_validate(
                        body["example"]
                    )
    for name, expected in spec["components"]["schemas"].items():
        model = getattr(schemas, name).model_json_schema(
            ref_template="#/components/schemas/{model}"
        )
        model.pop("$defs", None)
        assert model == expected
