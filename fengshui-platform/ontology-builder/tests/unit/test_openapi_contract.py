import json
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SPEC_PATH = PROJECT_ROOT / "docs_src" / "api" / "openapi.yaml"
CATALOG_PATH = PROJECT_ROOT / "sparql" / "query_catalog.json"


def test_production_openapi_contract_has_versioned_read_only_surface() -> None:
    spec = yaml.safe_load(SPEC_PATH.read_text(encoding="utf-8"))
    paths = spec["paths"]

    assert spec["openapi"] == "3.1.0"
    assert spec["servers"][0]["url"] == "/api/v1"
    assert set(paths) == {
        "/healthz",
        "/ontology/classes",
        "/ontology/instances",
        "/queries",
        "/queries/{domain}/{queryId}",
        "/queries/{domain}/{queryId}/run",
    }
    assert spec["security"] == [{"BearerAuth": []}]
    assert paths["/healthz"]["get"]["security"] == []
    assert paths["/queries/{domain}/{queryId}/run"]["post"]["requestBody"]

    mutating_operations = {"put", "patch", "delete"}
    for path_item in paths.values():
        assert not mutating_operations.intersection(path_item)
    assert [
        path for path, item in paths.items() if "post" in item
    ] == ["/queries/{domain}/{queryId}/run"]


def test_openapi_domains_match_the_query_catalog() -> None:
    spec = yaml.safe_load(SPEC_PATH.read_text(encoding="utf-8"))
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))

    assert set(spec["components"]["schemas"]["Domain"]["enum"]) == set(
        catalog["domains"]
    )
