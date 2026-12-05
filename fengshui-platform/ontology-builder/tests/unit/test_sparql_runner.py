import re
import sys
from pathlib import Path

import pytest
import requests
from rdflib.plugins.sparql.parser import parseQuery

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from sparql.run_query import QueryRunner  # noqa: E402


@pytest.fixture
def runner() -> QueryRunner:
    return QueryRunner()


def test_catalog_queries_parse_and_parameters_match_templates(
    runner: QueryRunner,
) -> None:
    queries = runner.list_queries()
    assert queries

    for entry in queries:
        query = runner.get_query(entry["domain"], entry["id"])
        assert query is not None, f"Could not load {entry['domain']}:{entry['id']}"
        parseQuery(query)
        params = {name: "test-value" for name in entry["params"]}
        if params:
            substituted = runner.substitute_params(query, params)
            for name in params:
                assert re.search(rf"VALUES\s+\?{re.escape(name)}\s*\{{", substituted)


def test_spatial_query_uses_all_catalogued_bounds(runner: QueryRunner) -> None:
    query = runner.get_query("geography", "Q11")
    assert query is not None

    substituted = runner.substitute_params(
        query,
        {"minLon": 116.0, "maxLon": 120.0, "minLat": 28.0, "maxLat": 31.0},
    )

    assert "REGEX" not in substituted
    assert "?longitude >= ?minLon" in substituted
    assert "VALUES ?minLon { 116.0 }" in substituted
    assert "VALUES ?maxLon { 120.0 }" in substituted
    assert "VALUES ?minLat { 28.0 }" in substituted
    assert "VALUES ?maxLat { 31.0 }" in substituted


def test_parameter_substitution_escapes_string_values(runner: QueryRunner) -> None:
    query = 'VALUES ?inputCaseId { "placeholder" }'
    value = 'case "quoted"\n} . ?s ?p ?o'

    substituted = runner.substitute_params(query, {"inputCaseId": value})

    assert (
        substituted
        == 'VALUES ?inputCaseId { "case \\"quoted\\"\\n} . ?s ?p ?o" }'
    )


def test_parameter_substitution_rejects_missing_or_invalid_names(
    runner: QueryRunner,
) -> None:
    with pytest.raises(ValueError, match="没有参数占位符"):
        runner.substitute_params("SELECT * WHERE {}", {"unknown": "value"})

    with pytest.raises(ValueError, match="无效的 SPARQL 参数名"):
        runner.substitute_params("SELECT * WHERE {}", {"name}": "value"})


@pytest.mark.parametrize(
    ("output_format", "accept_header"),
    [
        ("csv", "text/csv"),
        ("tsv", "text/tab-separated-values"),
    ],
)
def test_execute_requests_and_returns_selected_delimited_format(
    runner: QueryRunner,
    monkeypatch: pytest.MonkeyPatch,
    output_format: str,
    accept_header: str,
) -> None:
    runner.get_query = lambda domain, query_id: "SELECT * WHERE {}"

    class MockResponse:
        text = "s\tp\nsubject\tpredicate\n"

        def raise_for_status(self) -> None:
            pass

    calls = {}

    def fake_post(endpoint: str, **kwargs: object) -> MockResponse:
        calls["endpoint"] = endpoint
        calls.update(kwargs)
        return MockResponse()

    monkeypatch.setattr("sparql.run_query.requests.post", fake_post)
    result = runner.execute("geography", "Q11", output_format=output_format)

    assert result == {output_format: MockResponse.text}
    assert calls["headers"]["Accept"] == accept_header


@pytest.mark.parametrize("output_format", ["csv", "tsv"])
def test_export_writes_delimited_response_text(
    runner: QueryRunner, tmp_path: Path, output_format: str
) -> None:
    output_path = tmp_path / "nested" / f"results.{output_format}"
    content = "subject,predicate\nexample,value\n"

    runner.export_results({output_format: content}, output_path, output_format)

    assert output_path.read_text(encoding="utf-8") == content


def test_health_check_handles_request_errors(
    runner: QueryRunner, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail_request(*args: object, **kwargs: object) -> None:
        raise requests.ConnectionError("offline")

    monkeypatch.setattr("sparql.run_query.requests.post", fail_request)

    assert runner.health_check() is False
