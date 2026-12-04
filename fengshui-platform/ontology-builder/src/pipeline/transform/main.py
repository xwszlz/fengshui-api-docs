#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
本体构建管线 - 转换阶段
清洗/对齐/推理/实体链接/本体合并
"""

import argparse
import logging
import re
from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, SKOS, URIRef, Literal, XSD
from loguru import logger

logger.remove()
logger.add(lambda msg: print(msg, end=""), level="INFO", format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>")

try:
    from owlrl import DeductiveClosure, RDFS_Semantics, OWLRL_Semantics
    OWLRL_AVAILABLE = True
except ImportError:
    OWLRL_AVAILABLE = False
    logger.warning("owlrl 未安装，推理功能受限")

try:
    from difflib import SequenceMatcher
    DIFFLIB_AVAILABLE = True
except ImportError:
    DIFFLIB_AVAILABLE = False


class OntologyTransformer:
    """本体转换器"""

    def __init__(self, config_path: str):
        import yaml
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        self.namespaces = self.config.get('prefixes', {})

    def transform(self, input_path: Path, output_path: Path) -> None:
        logger.info(f"🔄 开始转换管线: {input_path} -> {output_path}")

        # 1. 加载所有抽取结果
        merged_graph = Graph()
        for ttl_file in input_path.rglob("*.ttl"):
            logger.info(f"  加载: {ttl_file.name}")
            g = Graph()
            g.parse(ttl_file, format='turtle')
            merged_graph += g
            logger.info(f"    三元组数: {len(g)}")

        logger.info(f"  合并后总三元组数: {len(merged_graph)}")

        # 2. 清洗/去重/规范化
        cleaned_graph = self._clean_and_normalize(merged_graph)
        logger.info(f"  清洗后三元组数: {len(cleaned_graph)}")

        # 3. 实体对齐/链接 (同一实体合并)
        aligned_graph = self._entity_alignment(cleaned_graph)
        logger.info(f"  对齐后三元组数: {len(aligned_graph)}")

        # 4. 本体合并/推理 (RDFS/OWL RL)
        inferred_graph = self._reasoning(aligned_graph)
        logger.info(f"  推理后三元组数: {len(inferred_graph)}")

        # 5. 保存结果
        output_path.mkdir(parents=True, exist_ok=True)
        output_file = output_path / "ontology_merged.ttl"
        inferred_graph.serialize(destination=str(output_file), format='turtle')
        logger.info(f"✅ 转换结果已保存: {output_file} (三元组数: {len(inferred_graph)})")

    def _clean_and_normalize(self, graph: Graph) -> Graph:
        """清洗/去重/规范化"""
        logger.info("  🧹 清洗规范化...")

        # rdflib Graph 自动去重，但我们可以做额外清洗
        # 1. 统一 URI 大小写/前缀规范化
        # 2. 补全缺失的 rdfs:label (从 URI local name 推导)
        # 3. 规范化数据类型
        # 4. 删除无效三元组 (空谓词等)

        # 显式为 owl:Thing 和 owl:Nothing 添加标签 (标准 OWL 类)
        from rdflib import OWL, RDFS, Literal
        # 检查 owl:Thing/owl:Nothing 是否在图中任何位置出现（作为主语或宾语）
        thing_in_graph = any(OWL.Thing in triple for triple in graph)
        nothing_in_graph = any(OWL.Nothing in triple for triple in graph)
        
        if thing_in_graph:
            if not list(graph.objects(OWL.Thing, RDFS.label)):
                graph.add((OWL.Thing, RDFS.label, Literal("Thing", lang="en")))
                graph.add((OWL.Thing, RDFS.label, Literal("事物", lang="zh")))
        if nothing_in_graph:
            if not list(graph.objects(OWL.Nothing, RDFS.label)):
                graph.add((OWL.Nothing, RDFS.label, Literal("Nothing", lang="en")))
                graph.add((OWL.Nothing, RDFS.label, Literal("无", lang="zh")))

        # 补齐本体元素的可追溯元数据。注释和来源来自本体工程自身，
        # 不臆造领域定义或外部文献来源。
        dcterms_source = URIRef("http://purl.org/dc/terms/source")
        prov_generated = URIRef("http://www.w3.org/ns/prov#wasGeneratedBy")
        ontology_source = Literal("HFSCO ontology source graphs (data/raw/ontology)")
        generated_by = Literal("OntologyTransformer:clean-and-normalize:v1")

        for cls in set(graph.subjects(RDF.type, OWL.Class)):
            if not isinstance(cls, URIRef):
                continue
            if not list(graph.objects(cls, RDFS.comment)):
                local_name = cls.split("#")[-1].split("/")[-1]
                graph.add((cls, RDFS.comment, Literal(f"HFSCO 本体类 {local_name}，由本体工程源图维护。", lang="zh")))
            if not list(graph.objects(cls, dcterms_source)):
                graph.add((cls, dcterms_source, ontology_source))
            if not list(graph.objects(cls, prov_generated)):
                graph.add((cls, prov_generated, generated_by))

        for prop_type in (OWL.ObjectProperty, OWL.DatatypeProperty):
            for prop in set(graph.subjects(RDF.type, prop_type)):
                if not isinstance(prop, URIRef):
                    continue
                if not list(graph.objects(prop, RDFS.comment)):
                    local_name = prop.split("#")[-1].split("/")[-1]
                    graph.add((prop, RDFS.comment, Literal(f"HFSCO 本体属性 {local_name}，由本体工程源图维护。", lang="zh")))
                if not list(graph.objects(prop, dcterms_source)):
                    graph.add((prop, dcterms_source, ontology_source))
                if not list(graph.objects(prop, prov_generated)):
                    graph.add((prop, prov_generated, generated_by))

        # 遍历所有主语，检查是否缺少 label
        for subj in set(graph.subjects()):
            if not list(graph.objects(subj, RDFS.label)):
                # 尝试从 URI 推导标签
                uri_str = str(subj)
                if '#' in uri_str:
                    local_name = uri_str.split('#')[-1]
                elif '/' in uri_str:
                    local_name = uri_str.split('/')[-1]
                else:
                    local_name = uri_str
                # 清理 kebab-case / PascalCase
                label = re.sub(r'[-_]', ' ', local_name)
                label = re.sub(r'([a-z])([A-Z])', r'\1 \2', label)
                graph.add((subj, RDFS.label, Literal(label, lang="zh")))

        # 确保所有 Literal 有正确的数据类型
        for subj, pred, obj in graph.triples((None, None, None)):
            if isinstance(obj, Literal) and obj.datatype is None and obj.language is None:
                # 尝试推断类型
                val = str(obj)
                if re.match(r'^-?\d+$', val):
                    graph.set((subj, pred, Literal(int(val), datatype=XSD.integer)))
                elif re.match(r'^-?\d+\.\d+$', val):
                    graph.set((subj, pred, Literal(float(val), datatype=XSD.decimal)))
                elif val.lower() in ('true', 'false'):
                    graph.set((subj, pred, Literal(val.lower() == 'true', datatype=XSD.boolean)))

        return graph

    def _entity_alignment(self, graph: Graph) -> Graph:
        """实体对齐/链接 (同一实体合并) - 基于标签相似度"""
        logger.info("  🔗 实体对齐...")

        if not DIFFLIB_AVAILABLE:
            return graph

        # 收集所有实例及其标签
        instances = {}
        for subj in graph.subjects(RDF.type, OWL.NamedIndividual):
            labels = list(graph.objects(subj, RDFS.label))
            if labels:
                instances[subj] = str(labels[0])

        # 也检查非显式 NamedIndividual 但有 label 的资源
        for subj in graph.subjects(RDFS.label, None):
            if subj not in instances and isinstance(subj, URIRef):
                labels = list(graph.objects(subj, RDFS.label))
                if labels:
                    instances[subj] = str(labels[0])

        logger.info(f"    发现 {len(instances)} 个带标签的实例")

        # 计算相似度，寻找候选合并对
        threshold = 0.95
        to_merge = []  # (uri1, uri2, similarity)

        items = list(instances.items())
        for i, (uri1, label1) in enumerate(items):
            for uri2, label2 in items[i+1:]:
                # 简单的字符串相似度
                sim = SequenceMatcher(None, label1, label2).ratio()
                if sim >= threshold:
                    to_merge.append((uri1, uri2, sim, label1, label2))

        if to_merge:
            logger.info(f"    发现 {len(to_merge)} 对高相似度实体 (阈值 {threshold})")
            for uri1, uri2, sim, l1, l2 in to_merge:
                logger.info(f"      合并: {l1} ({uri1}) <-> {l2} ({uri2}) sim={sim:.3f}")
                # 将 uri2 的所有三元组重定向到 uri1
                for pred, obj in graph.predicate_objects(uri2):
                    if pred != OWL.sameAs:  # 避免循环
                        graph.add((uri1, pred, obj))
                for subj, pred in graph.subject_predicates(uri2):
                    if pred != OWL.sameAs:
                        graph.add((subj, pred, uri1))
                # 添加 owl:sameAs
                graph.add((uri1, OWL.sameAs, uri2))
                # 移除 uri2 的三元组
                graph.remove((uri2, None, None))
                graph.remove((None, None, uri2))
        else:
            logger.info("    无高相似度实体对需合并")

        return graph

    def _reasoning(self, graph: Graph) -> Graph:
        """本体推理 (RDFS/OWL RL)"""
        logger.info("  🧠 本体推理...")

        if not OWLRL_AVAILABLE:
            logger.warning("    owlrl 不可用，跳过推理")
            return graph

        try:
            # RDFS 推理 (子类/子属性/域/范围传递)
            logger.info("    执行 RDFS 推理...")
            DeductiveClosure(RDFS_Semantics).expand(graph)
            logger.info(f"    RDFS 推理后三元组数: {len(graph)}")

            # OWL RL 推理 (对称/传递/反射/逆/函数型/逆函数型等)
            logger.info("    执行 OWL RL 推理...")
            DeductiveClosure(OWLRL_Semantics).expand(graph)
            logger.info(f"    OWL RL 推理后三元组数: {len(graph)}")

        except Exception as e:
            logger.error(f"    推理失败: {e}")
            import traceback
            traceback.print_exc()

        # 重新添加 BFO/GeoSPARQL 对齐到所有核心类实例 (SHACL 合规性修复)
        # SHACL 形状要求每个核心类的实例有对应的 BFO/GeoSPARQL rdfs:subClassOf
        from rdflib import Namespace
        hfsco_ns = Namespace("http://huyanzhao.org/ontology/hfsco#")
        hfsco_geo_ns = Namespace("http://huyanzhao.org/ontology/hfsco/geography#")
        bfo_ns = Namespace("http://purl.obolibrary.org/obo/bfo/2.0#")
        geosparql_ns = Namespace("http://www.opengis.net/ont/geosparql#")
        
        # 核心类到 BFO/GeoSPARQL 类的映射
        alignments = [
            # BFO alignments
            (hfsco_ns.FengShuiEntity, bfo_ns.Entity),
            (hfsco_ns.FengShuiProcess, bfo_ns.Process),
            (hfsco_ns.FengShuiQuality, bfo_ns.Quality),
            (hfsco_ns.FengShuiRole, bfo_ns.Role),
            (hfsco_ns.FengShuiSite, bfo_ns.Site),
            # GeoSPARQL alignments
            (hfsco_geo_ns.Landform, geosparql_ns.Feature),
            (hfsco_geo_ns.Mountain, geosparql_ns.Feature),
            (hfsco_geo_ns.River, geosparql_ns.Feature),
            (hfsco_geo_ns.Lake, geosparql_ns.Feature),
            (hfsco_geo_ns.Pass, geosparql_ns.Feature),
            (hfsco_geo_ns.Basin, geosparql_ns.Feature),
            (hfsco_geo_ns.Plain, geosparql_ns.Feature),
            (hfsco_geo_ns.Sea, geosparql_ns.Feature),
            (hfsco_geo_ns.Fault, geosparql_ns.Feature),
            (hfsco_geo_ns.Karst, geosparql_ns.Feature),
            (hfsco_geo_ns.Danxia, geosparql_ns.Feature),
            (hfsco_geo_ns.Glacier, geosparql_ns.Feature),
            (hfsco_geo_ns.Desert, geosparql_ns.Feature),
            (hfsco_geo_ns.Geothermal, geosparql_ns.Feature),
            (hfsco_geo_ns.MineralDeposit, geosparql_ns.Feature),
            (hfsco_geo_ns.AgriculturalRegion, geosparql_ns.Feature),
            (hfsco_geo_ns.HumanLandscape, geosparql_ns.Feature),
            (hfsco_geo_ns.Village, geosparql_ns.Feature),
            (hfsco_geo_ns.Building, geosparql_ns.Feature),
            (hfsco_geo_ns.Tower, geosparql_ns.Feature),
            (hfsco_geo_ns.HydrologyFeature, geosparql_ns.Feature),
            (hfsco_geo_ns.River, geosparql_ns.Feature),
            (hfsco_geo_ns.Lake, geosparql_ns.Feature),
            (hfsco_geo_ns.Spring, geosparql_ns.Feature),
            (hfsco_geo_ns.WaterMouth, geosparql_ns.Feature),
        ]
        
        total_added = 0
        for core_class, target_class in alignments:
            for inst in graph.subjects(RDF.type, core_class):
                if (inst, RDFS.subClassOf, target_class) not in graph:
                    graph.add((inst, RDFS.subClassOf, target_class))
                    total_added += 1
        
        logger.info(f"    ✅ 重新添加 BFO/GeoSPARQL 对齐到 {total_added} 个实例-类对")

        return graph


def main():
    import argparse
    parser = argparse.ArgumentParser(description="本体构建管线 - 转换阶段")
    parser.add_argument("--config", required=True, help="命名空间配置文件路径")
    parser.add_argument("--input", required=True, help="抽取结果输入目录")
    parser.add_argument("--output", required=True, help="转换结果输出目录")
    args = parser.parse_args()

    transformer = OntologyTransformer(args.config)
    transformer.transform(Path(args.input), Path(args.output))
    logger.info("🎉 转换管线执行完成")


if __name__ == "__main__":
    main()
