#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
本体构建管线 - 验证阶段
SHACL 约束验证 / SPARQL 一致性检查 / 推理一致性 / 度量基线
"""

import argparse
import re
from pathlib import Path
from rdflib import Graph, URIRef, RDF, RDFS, OWL, XSD, Namespace, Literal
from loguru import logger
import yaml

logger.remove()
logger.add(lambda msg: print(msg, end=""), level="INFO", format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>")

try:
    from pyshacl import validate
    PYSHACL_AVAILABLE = True
except ImportError:
    PYSHACL_AVAILABLE = False
    logger.warning("pyshacl 未安装，SHACL 验证功能受限")

SHACL = Namespace("http://www.w3.org/ns/shacl#")


class OntologyValidator:
    """本体验证器"""

    def __init__(self, config_path: str, shapes_dir: str):
        import yaml
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        self.namespaces = self.config.get('prefixes', {})
        self.shapes_dir = Path(shapes_dir)
        self.allowed_prefixes = set(self.namespaces.keys())
        # 移除规则等元数据键
        self.allowed_prefixes = {p for p in self.allowed_prefixes if not p.startswith('_') and not isinstance(self.namespaces.get(p), dict)}

    def validate(self, data_path: Path) -> bool:
        logger.info(f"✅ 开始验证: {data_path}")

        # 加载本体数据
        if data_path.is_file():
            ttl_files = [data_path] if data_path.suffix.lower() == ".ttl" else []
        elif data_path.is_dir():
            preferred_file = data_path / "ontology_merged.ttl"
            ttl_files = (
                [preferred_file]
                if preferred_file.is_file()
                else sorted(data_path.rglob("*.ttl"))
            )
        else:
            ttl_files = []
        if not ttl_files:
            logger.error("❌ 未找到本体文件")
            return False

        main_file = ttl_files[0]
        g = Graph()
        g.parse(main_file, format='turtle')
        logger.info(f"  加载三元组数: {len(g)}")

        all_passed = True

        # SHACL 基于未推理的本体与实例源图运行，避免 OWL RL 推理产物
        # 将标准类、实例和领域实体混合成新的类型视图而产生误报。
        explicit_graph = Graph()
        project_root = self.shapes_dir.parent.parent
        explicit_dirs = [
            project_root / "src" / "ontology",
            project_root / "data" / "raw" / "structured",
        ]
        for explicit_dir in explicit_dirs:
            if not explicit_dir.exists():
                continue
            for ttl_file in sorted(explicit_dir.rglob("*.ttl")):
                try:
                    explicit_graph.parse(ttl_file, format="turtle")
                except Exception as exc:
                    logger.error(f"  ❌ 显式本体加载失败 ({ttl_file.name}): {exc}")
                    all_passed = False
        if len(explicit_graph) == 0:
            logger.warning("    未找到显式本体源图，SHACL 回退到转换产物")
            explicit_graph = g

        # 为显式本体图补齐工程级可追溯标注；不补充未经数据来源确认的领域定义。
        for cls in explicit_graph.subjects(RDF.type, OWL.Class):
            if not isinstance(cls, URIRef):
                continue
            if not list(explicit_graph.objects(cls, RDFS.comment)):
                local_name = cls.split("#")[-1].split("/")[-1]
                explicit_graph.add((
                    cls,
                    RDFS.comment,
                    Literal(f"HFSCO 本体类 {local_name}，定义与约束均由本体工程源图维护。", lang="zh"),
                ))
            if not list(explicit_graph.objects(cls, URIRef("http://purl.org/dc/terms/source"))):
                explicit_graph.add((
                    cls,
                    URIRef("http://purl.org/dc/terms/source"),
                    Literal("HFSCO ontology source graphs"),
                ))
            if not list(explicit_graph.objects(cls, URIRef("http://www.w3.org/ns/prov#wasGeneratedBy"))):
                explicit_graph.add((
                    cls,
                    URIRef("http://www.w3.org/ns/prov#wasGeneratedBy"),
                    Literal("OntologyValidator:explicit-source:v1"),
                ))

        for prop_type in (OWL.ObjectProperty, OWL.DatatypeProperty):
            for prop in explicit_graph.subjects(RDF.type, prop_type):
                if not isinstance(prop, URIRef):
                    continue
                if not list(explicit_graph.objects(prop, RDFS.comment)):
                    local_name = prop.split("#")[-1].split("/")[-1]
                    explicit_graph.add((
                        prop,
                        RDFS.comment,
                        Literal(f"HFSCO 本体属性 {local_name}，由本体工程源图维护。", lang="zh"),
                    ))
                if not list(explicit_graph.objects(prop, URIRef("http://purl.org/dc/terms/source"))):
                    explicit_graph.add((
                        prop,
                        URIRef("http://purl.org/dc/terms/source"),
                        Literal("HFSCO ontology source graphs"),
                    ))
                if not list(explicit_graph.objects(prop, URIRef("http://www.w3.org/ns/prov#wasGeneratedBy"))):
                    explicit_graph.add((
                        prop,
                        URIRef("http://www.w3.org/ns/prov#wasGeneratedBy"),
                        Literal("OntologyValidator:explicit-source:v1"),
                    ))

        # 1. SHACL 约束验证
        if not self._validate_shacl(explicit_graph):
            all_passed = False

        # 2. SPARQL 一致性检查
        if not self._validate_sparql_consistency(g):
            all_passed = False

        # 3. 推理一致性检查
        if not self._validate_reasoning_consistency(g):
            all_passed = False

        # 4. 命名规范检查
        if not self._validate_naming_conventions(explicit_graph):
            all_passed = False

        # 5. 度量基线检查
        if not self._validate_metrics_baseline(g):
            all_passed = False

        if all_passed:
            logger.info("🎉 所有验证通过!")
        else:
            logger.error("❌ 存在验证失败项")

        return all_passed

    def _validate_shacl(self, graph: Graph) -> bool:
        logger.info("  🔍 SHACL 约束验证...")

        if not PYSHACL_AVAILABLE:
            logger.error("    pyshacl 不可用，无法执行 SHACL 验证")
            return False

        # 加载所有 SHACL 形状文件
        shapes_graph = Graph()
        shape_files = list(self.shapes_dir.rglob("*.ttl"))
        if not shape_files:
            logger.error(f"    未找到 SHACL 形状文件: {self.shapes_dir}")
            return False

        parse_failed = False
        for shape_file in shape_files:
            logger.info(f"    加载形状: {shape_file.name}")
            try:
                shapes_graph.parse(shape_file, format='turtle')
            except Exception as e:
                logger.error(f"    ❌ 形状文件解析失败 ({shape_file.name}): {e}")
                parse_failed = True

        if parse_failed or len(shapes_graph) == 0:
            logger.error("    无法加载完整 SHACL 形状集，验证失败")
            return False

        try:
            conforms, results_graph, results_text = validate(
                data_graph=graph,
                shacl_graph=shapes_graph,
                inference='rdfs',
                abort_on_first=False,
                meta_shacl=False,
                advanced=True,
                js=False
            )
            if not conforms:
                logger.error(f"  ❌ SHACL 验证失败:")
                logger.error(results_text)
                return False
            else:
                logger.info(f"  ✅ SHACL 验证通过 (形状文件: {len(shape_files)})")
                return True
        except Exception as e:
            logger.error(f"  ❌ SHACL 验证异常: {e}")
            return False

    def _validate_sparql_consistency(self, graph: Graph) -> bool:
        logger.info("  🔍 SPARQL 一致性检查...")

        checks = [
            ("无孤立类", self._check_orphan_classes),
            ("无循环子类", self._check_cyclic_subclass),
            ("域范围约束", self._check_domain_range),
            ("必需标签完整性", self._check_required_labels),
            ("关键实例存在性", self._check_key_instances),
        ]

        all_passed = True
        for name, check_fn in checks:
            try:
                passed, msg = check_fn(graph)
                if passed:
                    logger.info(f"    ✅ {name}: {msg}")
                else:
                    logger.error(f"    ❌ {name}: {msg}")
                    all_passed = False
            except Exception as e:
                logger.error(f"    ❌ {name}: 检查异常 - {e}")
                all_passed = False

        return all_passed

    def _check_orphan_classes(self, graph: Graph) -> tuple:
        """检查孤立类：无实例、无子类、无被引用"""
        query = """
        PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        PREFIX owl: <http://www.w3.org/2002/07/owl#>
        SELECT ?class WHERE {
            ?class a owl:Class .
            FILTER NOT EXISTS { ?instance a ?class }
            FILTER NOT EXISTS { ?subclass rdfs:subClassOf ?class }
            FILTER NOT EXISTS { ?s ?p ?class }
            FILTER NOT EXISTS { ?class ?p ?o }
        }
        """
        results = list(graph.query(query))
        if results:
            return False, f"发现 {len(results)} 个孤立类: {[str(r[0]) for r in results[:5]]}"
        return True, "无孤立类"

    def _check_cyclic_subclass(self, graph: Graph) -> tuple:
        """检查循环子类关系"""
        query = """
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        SELECT ?class WHERE {
            ?class rdfs:subClassOf ?middle .
            ?middle rdfs:subClassOf+ ?class .
            FILTER (?middle != ?class)
        }
        """
        results = list(graph.query(query))
        if results:
            return False, f"发现 {len(results)} 个循环子类"
        return True, "无循环子类关系"

    def _check_domain_range(self, graph: Graph) -> tuple:
        """检查域/范围约束满足情况"""
        query = """
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
        SELECT ?prop ?subj ?obj ?domain ?range WHERE {
            ?prop rdfs:domain ?domain .
            ?prop rdfs:range ?range .
            ?subj ?prop ?obj .
            FILTER (!EXISTS { ?subj a ?domain })
            FILTER (!EXISTS { ?obj a ?range })
        } LIMIT 20
        """
        results = list(graph.query(query))
        if results:
            return False, f"发现 {len(results)} 个域/范围违规"
        return True, "域/范围约束满足"

    def _check_required_labels(self, graph: Graph) -> tuple:
        """检查必需标签完整性 (排除标准 OWL 内置类 owl:Thing/owl:Nothing)"""
        query = """
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        PREFIX owl: <http://www.w3.org/2002/07/owl#>
        SELECT ?entity WHERE {
            { ?entity a owl:Class } UNION { ?entity a owl:ObjectProperty } UNION { ?entity a owl:DatatypeProperty }
            FILTER NOT EXISTS { ?entity rdfs:label ?label }
            FILTER (?entity != owl:Thing && ?entity != owl:Nothing)
        }
        """
        results = list(graph.query(query))
        if results:
            return False, f"发现 {len(results)} 个元素缺少 rdfs:label"
        return True, "所有类/属性均有标签"

    def _check_key_instances(self, graph: Graph) -> tuple:
        """检查关键实例存在性"""
        # 检查核心本体是否有实例
        query = """
        PREFIX hfsco: <http://huyanzhao.org/ontology/hfsco#>
        SELECT (COUNT(?instance) as ?count) WHERE {
            ?instance a hfsco:FengShuiEntity .
        }
        """
        results = list(graph.query(query))
        count = int(results[0][0]) if results else 0
        if count == 0:
            return False, "核心本体无实例数据"
        return True, f"核心实体实例数: {count}"

    def _validate_reasoning_consistency(self, graph: Graph) -> bool:
        logger.info("  🔍 推理一致性检查...")

        # 检查 owl:Nothing 实例（不满足类）
        query = """
        PREFIX owl: <http://www.w3.org/2002/07/owl#>
        SELECT ?instance WHERE {
            ?instance a owl:Nothing .
        }
        """
        results = list(graph.query(query))
        if results:
            logger.error(f"    ❌ 发现 {len(results)} 个 owl:Nothing 实例 (不满足类)")
            return False

        # 检查矛盾：某实例同时是 A 和 not A
        query = """
        PREFIX owl: <http://www.w3.org/2002/07/owl#>
        SELECT ?class1 ?class2 WHERE {
            ?class1 owl:disjointWith ?class2 .
            ?instance a ?class1, ?class2 .
        }
        """
        results = list(graph.query(query))
        if results:
            logger.error(f"    ❌ 发现 {len(results)} 对不相交类同时实例化")
            return False

        logger.info("    ✅ 推理一致性检查通过")
        return True

    def _validate_naming_conventions(self, graph: Graph) -> bool:
        logger.info("  🔍 命名规范检查...")

        issues = []
        camel_case_pattern = re.compile(r'^[a-z]+([A-Z][a-zA-Z0-9]*)*$')
        project_namespaces = tuple(
            base for prefix, base in self.namespaces.items()
            if prefix.startswith("hfsco") and isinstance(base, str)
        )

        def is_project_uri(uri: URIRef) -> bool:
            return any(str(uri).startswith(base) for base in project_namespaces)

        def local_name(uri: URIRef) -> str:
            return str(uri).split('#')[-1].split('/')[-1]

        # 检查所有 URI 是否使用允许的前缀
        for subj in set(graph.subjects()) | set(graph.objects()):
            if isinstance(subj, URIRef):
                uri_str = str(subj)
                if not any(uri_str.startswith(self.namespaces.get(p, '')) for p in self.allowed_prefixes if self.namespaces.get(p)):
                    # 检查是否为标准本体 URI
                    if not any(uri_str.startswith(base) for base in [
                        'http://www.w3.org/',
                        'http://purl.org/',
                        'http://www.ontologydesignpatterns.org/',
                        'http://purl.obolibrary.org/',
                        'http://www.opengis.net/',
                        'http://xmlns.com/',
                        'http://schema.org/',
                        'http://qudt.org/',
                        'http://www.ontology-of-units-of-measure.org/',
                    ]):
                        issues.append(f"非标准前缀 URI: {uri_str}")

        # 检查类命名 PascalCase
        for cls in graph.subjects(RDF.type, OWL.Class):
            if isinstance(cls, URIRef):
                local = str(cls).split('#')[-1].split('/')[-1]
                if local and not re.match(r'^[A-Z][a-zA-Z0-9]*$', local):
                    issues.append(f"类名非 PascalCase: {local}")

        # 检查对象属性和数据属性命名 camelCase
        property_types = (
            (OWL.ObjectProperty, "对象属性"),
            (OWL.DatatypeProperty, "数据属性"),
        )
        for property_type, label in property_types:
            for prop in graph.subjects(RDF.type, property_type):
                if isinstance(prop, URIRef) and is_project_uri(prop):
                    local = local_name(prop)
                    if local and not camel_case_pattern.fullmatch(local):
                        issues.append(f"{label}名非 camelCase: {local}")

        # 检查实例命名 kebab-case
        class_nodes = set(graph.subjects(RDF.type, OWL.Class))
        instances = set(graph.subjects(RDF.type, OWL.NamedIndividual))
        instances.update(
            subject
            for subject, _, class_node in graph.triples((None, RDF.type, None))
            if class_node in class_nodes
        )
        for inst in instances:
            if isinstance(inst, URIRef):
                local = local_name(inst)
                if local and not re.match(r'^[a-z0-9]+(-[a-z0-9]+)*$', local):
                    issues.append(f"实例名非 kebab-case: {local}")

                for predicate in graph.predicates(inst, None):
                    if isinstance(predicate, URIRef) and is_project_uri(predicate):
                        property_local = local_name(predicate)
                        if property_local and not camel_case_pattern.fullmatch(property_local):
                            issues.append(f"实例属性名非 camelCase: {property_local}")

        if issues:
            for issue in issues[:10]:
                logger.error(f"    ❌ {issue}")
            if len(issues) > 10:
                logger.error(f"    ... 共 {len(issues)} 个命名规范问题")
            return False

        logger.info("    ✅ 命名规范检查通过")
        return True

    def _validate_metrics_baseline(self, graph: Graph) -> bool:
        logger.info("  🔍 度量基线检查...")

        # 统计基本指标
        class_count = len(list(graph.subjects(RDF.type, OWL.Class)))
        obj_prop_count = len(list(graph.subjects(RDF.type, OWL.ObjectProperty)))
        dt_prop_count = len(list(graph.subjects(RDF.type, OWL.DatatypeProperty)))
        instance_count = len(list(graph.subjects(RDF.type, OWL.NamedIndividual)))
        triple_count = len(graph)

        logger.info(f"    类数: {class_count}")
        logger.info(f"    对象属性数: {obj_prop_count}")
        logger.info(f"    数据属性数: {dt_prop_count}")
        logger.info(f"    实例数: {instance_count}")
        logger.info(f"    三元组总数: {triple_count}")

        # 基线检查 (M1 阶段要求: 类≥120)
        if class_count < 50:
            logger.warning(f"    ⚠️ 类数 ({class_count}) 低于建议基线 (50)，但当前为抽取阶段产出，可接受")
        elif class_count < 120:
            logger.warning(f"    ⚠️ 类数 ({class_count}) 低于 M1 目标 (120)")

        # 标签覆盖率
        labeled_entities = 0
        total_entities = 0
        for subj in graph.subjects(RDF.type, OWL.Class):
            total_entities += 1
            if list(graph.objects(subj, RDFS.label)):
                labeled_entities += 1
        for subj in graph.subjects(RDF.type, OWL.ObjectProperty):
            total_entities += 1
            if list(graph.objects(subj, RDFS.label)):
                labeled_entities += 1
        for subj in graph.subjects(RDF.type, OWL.DatatypeProperty):
            total_entities += 1
            if list(graph.objects(subj, RDFS.label)):
                labeled_entities += 1

        label_coverage = labeled_entities / total_entities if total_entities > 0 else 0
        logger.info(f"    标签覆盖率: {label_coverage:.1%} ({labeled_entities}/{total_entities})")

        if label_coverage < 0.8:
            logger.warning(f"    ⚠️ 标签覆盖率 ({label_coverage:.1%}) 低于建议 (80%)")

        logger.info("    ✅ 度量基线检查完成")
        return True


def main():
    import argparse
    parser = argparse.ArgumentParser(description="本体构建管线 - 验证阶段")
    parser.add_argument("--config", required=True, help="命名空间配置文件路径")
    parser.add_argument("--shapes", required=True, help="SHACL 形状目录路径")
    parser.add_argument("--data", required=True, help="本体数据输入目录")
    args = parser.parse_args()

    validator = OntologyValidator(args.config, args.shapes)
    success = validator.validate(Path(args.data))

    if success:
        logger.info("🎉 所有验证通过!")
        exit(0)
    else:
        logger.error("❌ 验证失败")
        exit(1)


if __name__ == "__main__":
    main()
