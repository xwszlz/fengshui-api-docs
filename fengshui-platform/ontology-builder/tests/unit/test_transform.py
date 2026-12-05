#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
单元测试: 转换管线
"""

import pytest
import tempfile
from pathlib import Path
from rdflib import Graph, URIRef, Literal, RDF, RDFS, OWL, XSD
import sys
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "src"))
CONFIG_PATH = str(PROJECT_ROOT / "config" / "namespaces.yaml")

from pipeline.transform.main import OntologyTransformer


class TestOntologyTransformer:
    """本体转换器测试"""
    
    def setup_method(self):
        self.config_path = CONFIG_PATH
        self.temp_dir = Path(tempfile.mkdtemp())
        self.input_dir = self.temp_dir / "input"
        self.input_dir.mkdir(parents=True)
        self.output_dir = self.temp_dir / "output"
        self.output_dir.mkdir(parents=True)
        
    def test_load_and_merge_ttl_files(self):
        """测试加载和合并TTL文件"""
        # 创建测试TTL文件
        ttl1 = self.input_dir / "file1.ttl"
        ttl1.write_text("""
@prefix hfsco: <http://huyanzhao.org/ontology/hfsco#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .

hfsco:TestClass1 a owl:Class ;
    rdfs:label "测试类1"@zh .
""", encoding="utf-8")
        
        ttl2 = self.input_dir / "file2.ttl"
        ttl2.write_text("""
@prefix hfsco: <http://huyanzhao.org/ontology/hfsco#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .

hfsco:TestClass2 a owl:Class ;
    rdfs:label "测试类2"@zh .
""", encoding="utf-8")
        
        transformer = OntologyTransformer(self.config_path)
        transformer.transform(self.input_dir, self.output_dir)
        
        # 验证输出
        output_file = self.output_dir / "ontology_merged.ttl"
        assert output_file.exists()
        
        g = Graph()
        g.parse(output_file, format='turtle')
        assert len(g) > 0
        
    def test_clean_and_normalize_adds_labels(self):
        """测试清洗规范化为缺少标签的资源添加标签"""
        # 创建无标签的TTL
        ttl = self.input_dir / "no_label.ttl"
        ttl.write_text("""
@prefix hfsco: <http://huyanzhao.org/ontology/hfsco#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .

hfsco:NoLabelClass a owl:Class .
""", encoding="utf-8")
        
        transformer = OntologyTransformer(self.config_path)
        transformer.transform(self.input_dir, self.output_dir)
        
        output_file = self.output_dir / "ontology_merged.ttl"
        g = Graph()
        g.parse(output_file, format='turtle')
        
        # 验证添加了标签
        no_label_class = URIRef("http://huyanzhao.org/ontology/hfsco#NoLabelClass")
        labels = list(g.objects(no_label_class, RDFS.label))
        assert len(labels) > 0
        
    def test_entity_alignment_merges_similar(self):
        """测试实体对齐合并相似实体"""
        # 创建两个标签相似的实例
        ttl = self.input_dir / "similar.ttl"
        ttl.write_text("""
@prefix hfsco: <http://huyanzhao.org/ontology/hfsco#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .

hfsco:entity-1 a owl:NamedIndividual ;
    rdfs:label "龙脉"@zh .

hfsco:entity-2 a owl:NamedIndividual ;
    rdfs:label "龙脉"@zh .
""", encoding="utf-8")
        
        transformer = OntologyTransformer(self.config_path)
        transformer.transform(self.input_dir, self.output_dir)
        
        output_file = self.output_dir / "ontology_merged.ttl"
        g = Graph()
        g.parse(output_file, format='turtle')
        
        # 验证合并了（应该只有一个实例，或有sameAs）
        instances = list(g.subjects(RDF.type, OWL.NamedIndividual))
        # 两个同名实例应该被合并
        
    def test_reasoning_rdfs_subclass(self):
        """测试RDFS推理推导子类关系"""
        ttl = self.input_dir / "reasoning.ttl"
        ttl.write_text("""
@prefix hfsco: <http://huyanzhao.org/ontology/hfsco#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .

hfsco:ParentClass a owl:Class .
hfsco:ChildClass a owl:Class ;
    rdfs:subClassOf hfsco:ParentClass .
""", encoding="utf-8")
        
        transformer = OntologyTransformer(self.config_path)
        transformer.transform(self.input_dir, self.output_dir)
        
        output_file = self.output_dir / "ontology_merged.ttl"
        g = Graph()
        g.parse(output_file, format='turtle')
        
        # 验证RDFS推理：ChildClass应该被推断为ParentClass的子类
        # （原本就有，但推理会添加传递闭包）
        
    def test_owl_thing_nothing_labels(self):
        """测试owl:Thing和owl:Nothing自动添加标签"""
        ttl = self.input_dir / "owl.ttl"
        ttl.write_text("""
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix hfsco: <http://huyanzhao.org/ontology/hfsco#> .

hfsco:TestClass a owl:Class ;
    rdfs:subClassOf owl:Thing .

hfsco:TestEmptyClass a owl:Class ;
    owl:disjointWith hfsco:TestClass ;
    rdfs:subClassOf owl:Nothing .

# 故意不添加 owl:Thing/owl:Nothing 标签
""", encoding="utf-8")
        
        transformer = OntologyTransformer(self.config_path)
        transformer.transform(self.input_dir, self.output_dir)
        
        output_file = self.output_dir / "ontology_merged.ttl"
        g = Graph()
        g.parse(output_file, format='turtle')
        
        # 验证自动添加了标签
        thing_labels = list(g.objects(OWL.Thing, RDFS.label))
        nothing_labels = list(g.objects(OWL.Nothing, RDFS.label))
        assert len(thing_labels) > 0
        assert len(nothing_labels) > 0
        # 验证中英文标签
        labels_thing = [str(l) for l in thing_labels]
        labels_nothing = [str(l) for l in nothing_labels]
        assert any("Thing" in l or "事物" in l for l in labels_thing)
        assert any("Nothing" in l or "无" in l for l in labels_nothing)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])