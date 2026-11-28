#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
直接加载 HFSCO 核心本体文件并运行完整管线
"""

import sys
sys.path.insert(0, "E:/胡焱照/fengshui-platform/ontology-builder/src")

from pathlib import Path
from rdflib import Graph
from loguru import logger
from pipeline.transform.main import OntologyTransformer
from pipeline.validate.main import OntologyValidator

logger.remove()
logger.add(lambda msg: print(msg, end=""), level="INFO", format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>")

def load_ontology_files():
    """加载 5 个核心本体文件"""
    ontology_dir = Path("E:/胡焱照/fengshui-platform/ontology-builder/data/raw/ontology")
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
    
    # 2. 保存合并本体到 processed
    processed_dir = Path("E:/胡焱照/fengshui-platform/ontology-builder/data/processed")
    save_merged(merged, processed_dir / "ontology_merged.ttl")
    
    # 3. 运行转换管线 (清洗/对齐/推理)
    logger.info("🔄 运行转换管线...")
    transformer = OntologyTransformer("E:/胡焱照/fengshui-platform/ontology-builder/config/namespaces.yaml")
    transformer.transform(processed_dir, processed_dir)
    
    # 4. 运行验证管线
    logger.info("✅ 运行验证管线...")
    validator = OntologyValidator(
        "E:/胡焱照/fengshui-platform/ontology-builder/config/namespaces.yaml",
        "E:/胡焱照/fengshui-platform/ontology-builder/config/shacl_shapes"
    )
    success = validator.validate(processed_dir)
    
    if success:
        logger.info("🎉 完整管线执行成功!")
        return 0
    else:
        logger.error("❌ 验证失败")
        return 1

if __name__ == "__main__":
    exit(main())
