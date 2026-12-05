import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from pipeline.load.main import OntologyLoader  # noqa: E402

CONFIG_PATH = PROJECT_ROOT / "config" / "namespaces.yaml"


@pytest.fixture
def loader() -> OntologyLoader:
    return OntologyLoader(CONFIG_PATH)


def write_graph(path: Path) -> None:
    path.write_text(
        "@prefix ex: <http://example.org/> .\nex:subject ex:predicate ex:object .\n",
        encoding="utf-8",
    )


def test_load_raises_when_input_file_is_missing(
    loader: OntologyLoader, tmp_path: Path
) -> None:
    with pytest.raises(FileNotFoundError, match="未找到 Turtle 本体文件"):
        loader.load(tmp_path / "missing", "fuseki")


def test_load_rejects_ambiguous_turtle_directory(
    loader: OntologyLoader, tmp_path: Path
) -> None:
    write_graph(tmp_path / "first.ttl")
    write_graph(tmp_path / "second.ttl")

    with pytest.raises(ValueError, match="多个 Turtle 文件"):
        loader.load(tmp_path, "fuseki")


@pytest.mark.parametrize("target", ["fuseki", "neo4j", "graphdb", "minio", "all"])
def test_load_does_not_claim_success_for_unimplemented_targets(
    loader: OntologyLoader, tmp_path: Path, target: str
) -> None:
    write_graph(tmp_path / "ontology_merged.ttl")

    with pytest.raises(NotImplementedError, match="no data was written"):
        loader.load(tmp_path, target)


def test_load_prefers_the_merged_graph(
    loader: OntologyLoader, tmp_path: Path
) -> None:
    write_graph(tmp_path / "ontology_merged.ttl")
    (tmp_path / "other.ttl").write_text("invalid turtle", encoding="utf-8")

    with pytest.raises(NotImplementedError, match="no data was written"):
        loader.load(tmp_path, "fuseki")
