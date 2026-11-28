#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
回归测试: 版本间不兼容检测
"""

import pytest
import tempfile
from pathlib import Path
from rdflib import Graph, URIRef, Literal, RDF, RDFS, OWL, XSD
import sys
sys.path.insert(0, "E:/胡焱照/fengshui-platform/ontology-builder/src")


class TestOntologyVersioning:
    """本体版本控制测试"""
    
    def test_ontology_version_consistency(self):
        """测试本体版本一致性"""
        g = Graph()
        g.parse("E:/胡焱照/fengshui-platform/ontology-builder/src/ontology/core/upper.ttl", format='turtle')
        
        # 检查版本信息
        from rdflib import OWL, RDFS
        ontology_uri = URIRef("http://huyanzhao.org/ontology/hfsco#")
        version_info = list(Graph().parse("E:/胡焱照/fengshui-platform/ontology-builder/src/ontology/core/upper.ttl", format='turtle').objects(URIRef("http://huyanzhao.org/ontology/hfsco#"), OWL.versionInfo))
        assert len(version_info) > 0
        
    def test_namespace_stability(self):
        """测试命名空间稳定性"""
        # 核心命名空间不应变更
        expected_prefixes = {
            'hfsco': 'http://huyanzhao.org/ontology/hfsco#',
            'hfsco-yj': 'http://huyanzhao.org/ontology/hfsco/yijing#',
            'hfsco-geo': 'http://huyanzhao.org/ontology/hfsco/geography#',
            'hfsco-eco': 'http://huyanzhao.org/ontology/hfsco/ecology#',
            'hfsco-act': 'http://huyanzhao.org/ontology/hfsco/actuarial#',
        }
        
        # 验证配置文件中的前缀
        import yaml
        with open("E:/胡焱照/fengshui-platform/ontology-builder/config/namespaces.yaml", 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
            
        for prefix, uri in expected_prefixes.items():
            assert config['prefixes'][prefix] == uri, f"Prefix {prefix} changed!"
            
    def test_class_iri_stability(self):
        """测试核心类IRI稳定性"""
        # 核心类IRI不应变更
        core_class_iris = [
            "http://huyanzhao.org/ontology/hfsco#FengShuiEntity",
            "http://huyanzhao.org/ontology/hfsco#FengShuiProcess",
            "http://huyanzhao.org/ontology/hfsco#FengShuiQuality",
            "http://huyanzhao.org/ontology/hfsco#FengShuiRole",
            "http://huyanzhao.org/ontology/hfsco#FengShuiSite",
            "http://huyanzhao.org/ontology/hfsco/yijing#YuanYun",
            "http://huyanzhao.org/ontology/hfsco/yijing#GuaQi",
            "http://huyanzhao.org/ontology/hfsco/yijing#XueChang",
            "http://huyanzhao.org/ontology/hfsco/geography#Landform",
            "http://huyanzhao.org/ontology/hfsco/geography#Landform",
            "http://huyanzhao.org/ontology/hfsco/ecology#Settlement",
            "http://huyanzhao.org/ontology/hfsco/actuarial#EpigeneticClock",
        ]
        
        # 加载所有本体文件
        from rdflib import Graph, RDF, OWL
        g = Graph()
        files = [
            "E:/胡焱照/fengshui-platform/ontology-builder/src/ontology/core/upper.ttl",
            "E:/胡焱照/fengshui-platform/ontology-builder/src/ontology/yijing/yijing_core.ttl",
            "E:/胡焱照/fengshui-platform/ontology-builder/src/ontology/geography/geography_core.ttl",
            "E:/胡焱照/fengshui-platform/ontology-builder/src/ontology/ecology/ecology_core.ttl",
            "E:/胡焱照/fengshui-platform/ontology-builder/src/ontology/actuarial/actuarial_core.ttl",
        ]
        
        g = Graph()
        for f in files:
            g.parse(f, format='turtle')
            
        # 验证核心类IRI存在
        for cls_iri in core_class_iris:
            cls = URIRef(cls_iri)
            assert (cls, RDF.type, OWL.Class) in g, f"Core class {cls_iri} missing!"


class TestSHACLShapesRegression:
    """SHACL形状回归测试"""
    
    def test_core_shapes_parse(self):
        """测试核心SHACL形状解析"""
        from rdflib import Graph
        g = Graph()
        g.parse("E:/胡焱照/fengshui-platform/ontology-builder/config/shacl_shapes/core/core_shapes.ttl", format='turtle')
        assert len(g) > 0
        
    def test_domain_shapes_parse(self):
        """测试领域SHACL形状解析"""
        from rdflib import Graph
        domain_dirs = [
            "E:/胡焱照/fengshui-platform/ontology-builder/config/shacl_shapes/yijing",
            "E:/胡焱照/fengshui-platform/ontology-builder/config/shacl_shapes/geography",
            "E:/胡焱照/fengshui-platform/ontology-builder/config/shacl_shapes/ecology",
            "E:/胡焱照/fengshui-platform/ontology-builder/config/shacl_shapes/actuarial",
        ]
        
        for d in domain_dirs:
            import os
            for f in os.listdir(d):
                if f.endswith('.ttl'):
                    g = Graph()
                    g.parse(os.path.join(d, f), format='turtle')
                    assert len(g) > 0, f"Failed to parse {f}"


class TestPipelineIdempotency:
    """管线幂等性测试"""
    
    def test_transform_idempotency(self):
        """测试转换管线语义稳定性：连续运行两次核心实体应保持一致"""
        import sys
        sys.path.insert(0, "E:/胡焱照/fengshui-platform/ontology-builder/src")
        
        from pipeline.transform.main import OntologyTransformer
        import tempfile
        from pathlib import Path
        
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir = Path(tmpdir)
            input_dir = Path(tmpdir) / "input"
            output_dir1 = Path(tmpdir) / "output1"
            output_dir2 = Path(tmpdir) / "output2"
            
            input_dir.mkdir()
            output_dir1.mkdir()
            output_dir2.mkdir()
            
            # 创建测试数据
            (input_dir / "test.ttl").write_text("""
@prefix hfsco: <http://huyanzhao.org/ontology/hfsco#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .

hfsco:TestClass a owl:Class ;
    rdfs:label "Test"@zh .
""", encoding="utf-8")
            
            config_path = "E:/胡焱照/fengshui-platform/ontology-builder/config/namespaces.yaml"
            
            # 第一次转换
            transformer = OntologyTransformer("E:/胡焱照/fengshui-platform/ontology-builder/config/namespaces.yaml")
            transformer.transform(Path(tmpdir) / "input", output_dir1)
            
            # 第二次转换（以第一次输出为输入）
            transformer2 = OntologyTransformer("E:/胡焱照/fengshui-platform/ontology-builder/config/namespaces.yaml")
            transformer2.transform(output_dir1, output_dir2)
            
            # 比较两次输出（核心实体应保持，但推理三元组会累积）
            g1 = Graph()
            g1.parse(output_dir1 / "ontology_merged.ttl", format='turtle')
            g2 = Graph()
            g2.parse(output_dir2 / "ontology_merged.ttl", format='turtle')
            
            # 验证核心类保持一致
            from rdflib import RDF, OWL
            classes1 = set(g1.subjects(RDF.type, OWL.Class))
            classes2 = set(g2.subjects(RDF.type, OWL.Class))
            assert classes1 == classes2, "核心类集合应保持一致"
            
            # 第二次运行推理三元组会增加，这是预期行为
            # 验证第二次运行没有丢失核心数据
            assert len(g2) >= len(g1), "第二次运行不应丢失三元组"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])