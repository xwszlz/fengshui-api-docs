#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
本体度量工具 - 生成度量报告
"""

import argparse
from pathlib import Path
from rdflib import Graph, URIRef, RDF, RDFS, OWL, XSD
from loguru import logger
import json
import yaml

logger.remove()
logger.add(lambda msg: print(msg, end=""), level="INFO", format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>")


class OntologyMetrics:
    """本体度量计算器"""
    
    def __init__(self):
        pass
        
    def compute_metrics(self, graph: Graph) -> dict:
        """计算本体度量指标"""
        metrics = {}
        
        # 基础统计
        metrics['basic'] = self._basic_stats(graph)
        
        # 类层级指标
        metrics['hierarchy'] = self._hierarchy_metrics(graph)
        
        # 属性指标
        metrics['properties'] = self._property_metrics(graph)
        
        # 实例指标
        metrics['instances'] = self._instance_metrics(graph)
        
        # 耦合度指标
        metrics['coupling'] = self._coupling_metrics(graph)
        
        # 文档完整度
        metrics['documentation'] = self._documentation_metrics(graph)
        
        # 命名规范合规
        metrics['naming'] = self._naming_compliance(graph)
        
        return metrics
        
    def _basic_stats(self, graph: Graph) -> dict:
        """基础统计"""
        from rdflib import RDF, OWL, RDFS
        
        classes = list(graph.subjects(RDF.type, OWL.Class))
        obj_props = list(graph.subjects(RDF.type, OWL.ObjectProperty))
        dt_props = list(graph.subjects(RDF.type, OWL.DatatypeProperty))
        individuals = list(graph.subjects(RDF.type, OWL.NamedIndividual))
        
        return {
            'triple_count': len(graph),
            'class_count': len(classes),
            'object_property_count': len(obj_props),
            'datatype_property_count': len(dt_props),
            'individual_count': len(individuals),
            'namespace_count': len(set(str(s).split('#')[0] + '#' for s in graph.subjects() if '#' in str(s)))
        }
        
    def _hierarchy_metrics(self, graph: Graph) -> dict:
        """类层级指标"""
        from rdflib import RDFS, OWL, RDF
        
        classes = list(graph.subjects(RDF.type, OWL.Class))
        
        # 计算层级深度
        depths = {}
        for cls in graph.subjects(RDF.type, OWL.Class):
            depths[str(cls)] = self._compute_depth(graph, cls)
            
        max_depth = max(depths.values()) if depths else 0
        avg_depth = sum(depths.values()) / len(depths) if depths else 0
        
        # 叶子类和根类
        leaf_classes = 0
        root_classes = 0
        for cls in graph.subjects(RDF.type, OWL.Class):
            children = list(graph.subjects(RDFS.subClassOf, cls))
            parents = list(graph.objects(cls, RDFS.subClassOf))
            if not children:
                leaf_classes += 1
            if not parents:
                root_classes += 1
                
        return {
            'max_depth': max_depth,
            'avg_depth': round(avg_depth, 2),
            'leaf_class_count': leaf_classes,
            'root_class_count': root_classes,
            'total_classes': len(list(graph.subjects(RDF.type, OWL.Class)))
        }
        
    def _compute_depth(self, graph: Graph, cls) -> int:
        """计算类在层级中的深度"""
        from rdflib import RDFS
        depth = 0
        current = cls
        visited = set()
        while True:
            parents = list(graph.objects(current, RDFS.subClassOf))
            if not parents or current in visited:
                break
            visited.add(current)
            current = parents[0]
            depth += 1
            if depth > 100:  # 防止循环
                break
        return depth
        
    def _property_metrics(self, graph: Graph) -> dict:
        """属性指标"""
        from rdflib import RDF, OWL, RDFS
        
        obj_props = list(graph.subjects(RDF.type, OWL.ObjectProperty))
        dt_props = list(graph.subjects(RDF.type, OWL.DatatypeProperty))
        
        # 带域/范围的属性比例
        obj_props_with_domain = 0
        obj_props_with_range = 0
        for prop in graph.subjects(RDF.type, OWL.ObjectProperty):
            if list(graph.objects(prop, RDFS.domain)):
                obj_props_with_domain += 1
            if list(graph.objects(prop, RDFS.range)):
                obj_props_with_range += 1
                
        dt_props_with_domain = 0
        dt_props_with_range = 0
        for prop in graph.subjects(RDF.type, OWL.DatatypeProperty):
            if list(graph.objects(prop, RDFS.domain)):
                dt_props_with_domain += 1
            if list(graph.objects(prop, RDFS.range)):
                dt_props_with_range += 1
                
        total_obj = len(obj_props) if obj_props else 1
        total_dt = len(dt_props) if dt_props else 1
        
        return {
            'object_property_count': len(obj_props),
            'datatype_property_count': len(dt_props),
            'obj_prop_domain_coverage': round(obj_props_with_domain / total_obj * 100, 1),
            'obj_prop_range_coverage': round(obj_props_with_range / total_obj * 100, 1),
            'dt_prop_domain_coverage': round(dt_props_with_domain / total_dt * 100, 1),
            'dt_prop_range_coverage': round(dt_props_with_range / total_dt * 100, 1),
        }
        
    def _instance_metrics(self, graph: Graph) -> dict:
        """实例指标"""
        from rdflib import RDF, OWL, RDFS
        
        individuals = list(graph.subjects(RDF.type, OWL.NamedIndividual))
        
        # 有标签的实例比例
        labeled = 0
        for ind in individuals:
            if list(graph.objects(ind, RDFS.label)):
                labeled += 1
                
        return {
            'individual_count': len(individuals),
            'labeled_individual_ratio': round(labeled / len(individuals) * 100, 1) if individuals else 0
        }
        
    def _coupling_metrics(self, graph: Graph) -> dict:
        """耦合度指标"""
        from rdflib import RDF, OWL, RDFS
        
        # 类间耦合：通过属性连接的类对数
        classes = list(graph.subjects(RDF.type, OWL.Class))
        class_uris = set(str(c) for c in classes)
        
        # 通过对象属性连接的类对
        connected_pairs = set()
        for prop in graph.subjects(RDF.type, OWL.ObjectProperty):
            domains = set(graph.objects(prop, RDFS.domain))
            ranges = set(graph.objects(prop, RDFS.range))
            for d in domains:
                for r in ranges:
                    if str(d) in class_uris and str(r) in class_uris:
                        connected_pairs.add((str(d), str(r)))
                        
        # 平均每个类连接的其他类数
        if classes:
            avg_connections = len(connected_pairs) / len(classes)
        else:
            avg_connections = 0
            
        return {
            'connected_class_pairs': len(connected_pairs),
            'avg_connections_per_class': round(avg_connections, 2)
        }
        
    def _documentation_metrics(self, graph: Graph) -> dict:
        """文档完整度指标"""
        from rdflib import RDF, OWL, RDFS
        
        classes = list(graph.subjects(RDF.type, OWL.Class))
        obj_props = list(graph.subjects(RDF.type, OWL.ObjectProperty))
        dt_props = list(graph.subjects(RDF.type, OWL.DatatypeProperty))
        
        total_elements = len(classes) + len(obj_props) + len(dt_props)
        
        # 带标签
        labeled = 0
        for elem in classes + obj_props + dt_props:
            if list(graph.objects(elem, RDFS.label)):
                labeled += 1
                
        # 带注释
        commented = 0
        for elem in classes + obj_props + dt_props:
            if list(graph.objects(elem, RDFS.comment)):
                commented += 1
                
        # 带来源
        sourced = 0
        for elem in classes + obj_props + dt_props:
            if list(graph.objects(elem, URIRef("http://purl.org/dc/terms/source"))):
                sourced += 1
                
        total = total_elements if total_elements > 0 else 1
        
        return {
            'total_elements': total_elements,
            'label_coverage': round(labeled / total * 100, 1),
            'comment_coverage': round(commented / total * 100, 1),
            'source_coverage': round(sourced / total * 100, 1)
        }
        
    def _naming_compliance(self, graph: Graph) -> dict:
        """命名规范合规度"""
        from rdflib import RDF, OWL, RDFS
        import re
        
        violations = {
            'class_not_pascal': 0,
            'obj_prop_not_camel': 0,
            'dt_prop_not_camel': 0,
            'individual_not_kebab': 0
        }
        
        # 检查类 PascalCase
        for cls in graph.subjects(RDF.type, OWL.Class):
            local = str(cls).split('#')[-1].split('/')[-1]
            if local and not re.match(r'^[A-Z][a-zA-Z0-9]*$', local):
                if not str(cls).startswith('http://www.w3.org/') and not str(cls).startswith('http://purl.obolibrary.org/'):
                    violations['class_not_pascal'] += 1
                    
        # 检查对象属性 camelCase 动词开头
        for prop in graph.subjects(RDF.type, OWL.ObjectProperty):
            local = str(prop).split('#')[-1].split('/')[-1]
            if local and not re.match(r'^[a-z]+([A-Z][a-zA-Z0-9]*)*$', local):
                if not str(prop).startswith('http://www.w3.org/') and not str(prop).startswith('http://purl.obolibrary.org/'):
                    violations['obj_prop_not_camel'] += 1
                    
        # 检查数据属性 camelCase 名词开头
        for prop in graph.subjects(RDF.type, OWL.DatatypeProperty):
            local = str(prop).split('#')[-1].split('/')[-1]
            if local and not re.match(r'^[a-z]+([A-Z][a-zA-Z0-9]*)*$', local):
                if not str(prop).startswith('http://www.w3.org/') and not str(prop).startswith('http://purl.obolibrary.org/'):
                    violations['dt_prop_not_camel'] += 1
                    
        # 检查实例 kebab-case
        for ind in graph.subjects(RDF.type, OWL.NamedIndividual):
            local = str(ind).split('#')[-1].split('/')[-1]
            if local and not re.match(r'^[a-z0-9]+(-[a-z0-9]+)*$', local):
                if not str(ind).startswith('http://www.w3.org/') and not str(ind).startswith('http://purl.obolibrary.org/'):
                    violations['individual_not_kebab'] += 1
                    
        total_violations = sum(violations.values())
        total_checked = sum(1 for _ in graph.subjects(RDF.type, OWL.Class)) + \
                       sum(1 for _ in graph.subjects(RDF.type, OWL.ObjectProperty)) + \
                       sum(1 for _ in graph.subjects(RDF.type, OWL.DatatypeProperty)) + \
                       sum(1 for _ in graph.subjects(RDF.type, OWL.NamedIndividual))
        
        compliance = round((1 - total_violations / max(total_checked, 1)) * 100, 1)
        
        return {
            'compliance_rate': compliance,
            'violations': violations,
            'total_checked': total_checked
        }
        
    def generate_report(self, metrics: dict, output_path: Path):
        """生成度量报告"""
        report = f"""# 本体度量报告

## 基础统计
- 三元组总数: {metrics['basic']['triple_count']}
- 类数量: {metrics['basic']['class_count']}
- 对象属性: {metrics['basic']['object_property_count']}
- 数据属性: {metrics['basic']['datatype_property_count']}
- 实例数: {metrics['basic']['individual_count']}
- 命名空间数: {metrics['basic']['namespace_count']}

## 类层级指标
- 最大深度: {metrics['hierarchy']['max_depth']}
- 平均深度: {metrics['hierarchy']['avg_depth']}
- 叶子类: {metrics['hierarchy']['leaf_class_count']}
- 根类: {metrics['hierarchy']['root_class_count']}
- 总类数: {metrics['hierarchy']['total_classes']}

## 属性指标
- 对象属性: {metrics['properties']['object_property_count']}
- 数据属性: {metrics['properties']['datatype_property_count']}
- 对象属性域覆盖: {metrics['properties']['obj_prop_domain_coverage']}%
- 对象属性范围覆盖: {metrics['properties']['obj_prop_range_coverage']}%
- 数据属性域覆盖: {metrics['properties']['dt_prop_domain_coverage']}%
- 数据属性范围覆盖: {metrics['properties']['dt_prop_range_coverage']}%

## 实例指标
- 实例总数: {metrics['instances']['individual_count']}
- 带标签实例比例: {metrics['instances']['labeled_individual_ratio']}%

## 耦合度指标
- 连接类对数: {metrics['coupling']['connected_class_pairs']}
- 平均每类连接数: {metrics['coupling']['avg_connections_per_class']}

## 文档完整度
- 总元素数: {metrics['documentation']['total_elements']}
- 标签覆盖率: {metrics['documentation']['label_coverage']}%
- 注释覆盖率: {metrics['documentation']['comment_coverage']}%
- 来源覆盖率: {metrics['documentation']['source_coverage']}%

## 命名规范合规
- 合规率: {metrics['naming']['compliance_rate']}%
- 类命名违规: {metrics['naming']['violations']['class_not_pascal']}
- 对象属性命名违规: {metrics['naming']['violations']['obj_prop_not_camel']}
- 数据属性命名违规: {metrics['naming']['violations']['dt_prop_not_camel']}
- 实例命名违规: {metrics['naming']['violations']['individual_not_kebab']}
- 合规率: {metrics['naming']['compliance_rate']}%
"""

        output_path.write_text(report, encoding='utf-8')
        logger.info(f"度量报告已生成: {output_path}")


def main():
    parser = argparse.ArgumentParser(description="本体度量报告生成器")
    parser.add_argument("--input", required=True, help="本体数据输入目录")
    parser.add_argument("--output", required=True, help="度量报告输出路径")
    args = parser.parse_args()
    
    input_dir = Path(args.input)
    output_path = Path(args.output)
    
    # 加载本体数据
    ttl_files = list(input_dir.rglob("*.ttl"))
    if not ttl_files:
        logger.error("未找到本体文件")
        return
        
    g = Graph()
    for ttl_file in ttl_files:
        logger.info(f"加载: {ttl_file}")
        g.parse(ttl_file, format='turtle')
        
    logger.info(f"加载三元组总数: {len(g)}")
    
    # 计算度量
    metrics_calculator = OntologyMetrics()
    metrics = metrics_calculator.compute_metrics(g)
    
    # 生成报告
    metrics_calculator.generate_report(metrics, Path(args.output))
    
    # 同时输出 JSON 格式
    json_path = Path(args.output).with_suffix('.json')
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(metrics, f, ensure_ascii=False, indent=2)
    logger.info(f"JSON度量数据已保存: {json_path}")


if __name__ == "__main__":
    main()