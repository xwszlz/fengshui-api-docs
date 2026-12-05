#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
本体构建管线 - 加载阶段
加载到 Fuseki / Neo4j / GraphDB / MinIO
"""

import argparse
from pathlib import Path

import yaml
from loguru import logger
from rdflib import Graph

logger.remove()
logger.add(
    lambda msg: print(msg, end=""),
    level="INFO",
    format=(
        "<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
        "<level>{message}</level>"
    ),
)


class OntologyLoader:
    """本体加载器"""

    def __init__(self, config_path: str | Path):
        with Path(config_path).open(encoding="utf-8") as config_file:
            self.config = yaml.safe_load(config_file)

    def load(self, input_path: Path, target: str) -> None:
        logger.info(f"📥 开始加载到 {target}: {input_path}")

        if target not in {"fuseki", "neo4j", "graphdb", "minio", "all"}:
            raise ValueError(f"未知加载目标: {target}")

        if input_path.is_file():
            ttl_files = [input_path] if input_path.suffix.lower() == ".ttl" else []
        elif input_path.is_dir():
            merged_file = input_path / "ontology_merged.ttl"
            ttl_files = (
                [merged_file]
                if merged_file.is_file()
                else sorted(input_path.rglob("*.ttl"))
            )
        else:
            ttl_files = []

        if not ttl_files:
            raise FileNotFoundError(f"未找到 Turtle 本体文件: {input_path}")
        if len(ttl_files) > 1:
            raise ValueError(
                f"输入目录包含多个 Turtle 文件且没有 ontology_merged.ttl: {input_path}"
            )

        main_file = ttl_files[0]
        logger.info(f"  加载文件: {main_file}")

        g = Graph()
        g.parse(main_file, format="turtle")
        logger.info(f"  三元组数: {len(g)}")

        if target == "all":
            raise NotImplementedError(
                "target 'all' is unavailable because storage adapters are not implemented; "
                "no data was written"
            )
        if target == "fuseki":
            self._load_to_fuseki(g)
        elif target == "neo4j":
            self._load_to_neo4j(g)
        elif target == "graphdb":
            self._load_to_graphdb(g)
        elif target == "minio":
            self._load_to_minio(main_file)

    def _load_to_fuseki(self, graph: Graph) -> None:
        raise NotImplementedError(
            "Fuseki storage adapter is not implemented; no data was written"
        )

    def _load_to_neo4j(self, graph: Graph) -> None:
        raise NotImplementedError(
            "Neo4j storage adapter is not implemented; no data was written"
        )

    def _load_to_graphdb(self, graph: Graph) -> None:
        raise NotImplementedError(
            "GraphDB storage adapter is not implemented; no data was written"
        )

    def _load_to_minio(self, file_path: Path) -> None:
        raise NotImplementedError(
            "MinIO storage adapter is not implemented; no data was written"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="本体构建管线 - 加载阶段")
    parser.add_argument("--config", required=True, help="命名空间配置文件路径")
    parser.add_argument("--input", required=True, help="转换结果输入目录")
    parser.add_argument(
        "--target",
        required=True,
        choices=["fuseki", "neo4j", "graphdb", "minio", "all"],
        help="加载目标",
    )
    args = parser.parse_args()

    loader = OntologyLoader(args.config)
    loader.load(Path(args.input), args.target)
    logger.info("🎉 加载管线执行完成")


if __name__ == "__main__":
    main()