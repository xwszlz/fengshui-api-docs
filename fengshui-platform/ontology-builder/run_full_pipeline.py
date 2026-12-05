#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
直接加载 HFSCO 核心本体文件并运行完整管线
"""

from pathlib import Path
from tempfile import TemporaryDirectory
import sys

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from rdflib import Graph
from loguru import logger
from pipeline.transform.main import OntologyTransformer
from pipeline.validate.main import OntologyValidator

logger.remove()
logger.add(lambda msg: print(msg, end=""), level="INFO", format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>")

def load_ontology_files():
    """加载 5 个核心本体文件"""
    ontology_dir = PROJECT_ROOT / "data" / "raw" / "ontology"
    files = [
        "upper.ttl",
        "yijing_core.ttl", 
        "geography_core.ttl",
        "ecology_core.ttl",
        "actuarial_core.ttl"
    ]
    
    merged = Graph()
    for f in files:
        path = ontology_dir / f
        logger.info(f"加载本体: {f}")
        g = Graph()
        g.parse(path, format='turtle')
        merged += g
        logger.info(f"  三元组数: {len(g)}")
    
    logger.info(f"合并后总三元组数: {len(merged)}")
    return merged

def save_merged(merged_graph, output_path):
    """保存合并后的本体"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    merged_graph.serialize(destination=str(output_path), format='turtle')
    logger.info(f"✅ 合并本体已保存: {output_path} (三元组数: {len(merged_graph)})")

def main():
    logger.info("🚀 开始 HFSCO 核心本体完整管线")
    
    # 1. 加载本体文件
    logger.info("📥 加载核心本体文件...")
    merged = load_ontology_files()
    
    # 2. 转换独立的源快照，避免读取 processed 中的旧推理结果
    processed_dir = PROJECT_ROOT / "data" / "processed"
    
    # 3. 运行转换管线 (清洗/对齐/推理)
    logger.info("🔄 运行转换管线...")
    transformer = OntologyTransformer(str(PROJECT_ROOT / "config" / "namespaces.yaml"))
    with TemporaryDirectory(prefix="hfsco-pipeline-input-") as temp_dir:
        source_dir = Path(temp_dir)
        save_merged(merged, source_dir / "ontology_merged.ttl")
        transformer.transform(source_dir, processed_dir)
    
    # 4. 运行验证管线
    logger.info("✅ 运行验证管线...")
    validator = OntologyValidator(
        str(PROJECT_ROOT / "config" / "namespaces.yaml"),
        str(PROJECT_ROOT / "config" / "shacl_shapes")
    )
    success = validator.validate(processed_dir / "ontology_merged.ttl")
    
    if success:
        logger.info("🎉 完整管线执行成功!")
        return 0
    else:
        logger.error("❌ 验证失败")
        return 1

if __name__ == "__main__":
    exit(main())
