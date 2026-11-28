#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
单元测试: 抽取管线
"""

import pytest
import tempfile
from pathlib import Path
from rdflib import Graph, URIRef, Literal, RDF, RDFS, OWL, XSD
import sys
sys.path.insert(0, "E:/胡焱照/fengshui-platform/ontology-builder/src")

from pipeline.extract.main import (
    TextCorpusExtractor,
    StructuredDataExtractor,
    StandardsExtractor,
    OntologyExtractor
)


class TestOntologyExtractorBase:
    """基类测试"""
    
    def setup_method(self):
        self.config_path = "E:/胡焱照/fengshui-platform/ontology-builder/config/namespaces.yaml"
        self.temp_dir = Path(tempfile.mkdtemp())
        
    def test_namespace_loading(self):
        extractor = TextCorpusExtractor(self.config_path)
        assert 'hfsco' in extractor.namespaces
        assert 'hfsco-yj' in extractor.namespaces
        assert 'bfo' in extractor.namespaces
        
    def test_uri_creation(self):
        extractor = TextCorpusExtractor(self.config_path)
        uri = extractor._create_uri("hfsco", "TestClass")
        assert str(uri) == "http://huyanzhao.org/ontology/hfsco#TestClass"
        
    def test_invalid_prefix(self):
        extractor = TextCorpusExtractor(self.config_path)
        with pytest.raises(ValueError):
            extractor._create_uri("invalid_prefix", "Test")


class TestTextCorpusExtractor:
    """文本语料抽取器测试"""
    
    def setup_method(self):
        self.config_path = "E:/胡焱照/fengshui-platform/ontology-builder/config/namespaces.yaml"
        self.temp_dir = Path(tempfile.mkdtemp())
        self.input_dir = self.temp_dir / "text"
        self.input_dir.mkdir(parents=True)
        
    def test_extract_chinese_text(self):
        """测试中文文本实体识别"""
        # 创建测试文本文件
        test_file = self.input_dir / "test.txt"
        test_file.write_text("元运是三元九运的基本时间单位。龙脉气场流动连贯。穴场明堂朝案水口。", encoding="utf-8")
        
        extractor = TextCorpusExtractor(self.config_path)
        output_file = self.temp_dir / "output.ttl"
        graph = extractor.extract(self.input_dir, output_file)
        
        # 验证生成了三元组
        assert len(graph) > 0
        
        # 验证识别了关键实体
        entities_found = 0
        for subj, pred, obj in graph.triples((None, RDF.type, None)):
            if "yijing" in str(subj) or "yijing" in str(obj):
                entities_found += 1
        assert entities_found > 0
        
    def test_extract_empty_file(self):
        """测试空文件处理"""
        test_file = self.input_dir / "empty.txt"
        test_file.write_text("", encoding="utf-8")
        
        extractor = TextCorpusExtractor(self.config_path)
        output_file = self.temp_dir / "output.ttl"
        graph = extractor.extract(self.input_dir, output_file)
        
        assert len(graph) == 0
        
    def test_json_file_extraction(self):
        """测试JSON文件抽取"""
        import json
        test_file = self.input_dir / "data.json"
        test_data = {"entity": "龙脉", "type": "地理要素", "properties": ["来龙", "去脉"]}
        test_file.write_text(json.dumps(test_data, ensure_ascii=False), encoding="utf-8")
        
        extractor = TextCorpusExtractor(self.config_path)
        output_file = self.temp_dir / "output.ttl"
        graph = extractor.extract(self.input_dir, output_file)
        
        assert len(graph) > 0


class TestStructuredDataExtractor:
    """结构化数据抽取器测试"""
    
    def setup_method(self):
        self.config_path = "E:/胡焱照/fengshui-platform/ontology-builder/config/namespaces.yaml"
        self.temp_dir = Path(tempfile.mkdtemp())
        self.input_dir = self.temp_dir / "structured"
        self.input_dir.mkdir(parents=True)
        
    def test_csv_catalog_extraction(self):
        """测试案例目录CSV抽取"""
        csv_content = """case_id,case_name,case_type,case_location,core_theory,core_data_indicator,core_outcome,status
CASE-TEST-001,测试案例,地理环境分析,北京,龙脉穴场分析,GIS模型/实地勘测,分析报告完成,✅ 落地"""
        
        csv_file = self.input_dir / "catalog.csv"
        csv_file.write_text(csv_content, encoding="utf-8")
        
        extractor = StructuredDataExtractor(self.config_path)
        output_file = self.temp_dir / "output.ttl"
        graph = extractor.extract(self.input_dir, output_file)
        
        # 验证生成了CaseStudy实例
        case_studies = list(graph.subjects(RDF.type, URIRef("http://huyanzhao.org/ontology/hfsco/extension#CaseStudy")))
        assert len(case_studies) == 1
        
        # 验证属性
        case = case_studies[0]
        labels = list(graph.objects(case, RDFS.label))
        assert any("测试案例" in str(l) for l in labels)
        
    def test_yaml_inventory_extraction(self):
        """测试YAML资产清单抽取"""
        yaml_content = """
version: "1.0"
assets:
  - asset_id: "ASSET-TEST-001"
    name: "测试数据资产"
    category: "测试类别"
    source: "测试来源"
    description: "测试描述"
    format: "CSV"
    scale: "100 MB"
    access_level: "公开"
    status: "🟢 已就绪"
    tags: ["测试", "样例"]
"""
        yaml_file = self.input_dir / "inventory.yaml"
        yaml_file.write_text(yaml_content, encoding="utf-8")
        
        extractor = StructuredDataExtractor(self.config_path)
        output_file = self.temp_dir / "output.ttl"
        graph = extractor.extract(self.input_dir, output_file)
        
        # 验证生成了DataAsset实例
        assets = list(graph.subjects(RDF.type, URIRef("http://huyanzhao.org/ontology/hfsco/extension#DataAsset")))
        assert len(assets) == 1


class TestStandardsExtractor:
    """标准规范抽取器测试"""
    
    def setup_method(self):
        self.config_path = "E:/胡焱照/fengshui-platform/ontology-builder/config/namespaces.yaml"
        self.temp_dir = Path(tempfile.mkdtemp())
        self.input_dir = self.temp_dir / "standards"
        self.input_dir.mkdir(parents=True)
        
    def test_placeholder_implementation(self):
        """测试占位实现不报错"""
        test_file = self.input_dir / "standard.txt"
        test_file.write_text("标准文档内容", encoding="utf-8")
        
        extractor = StandardsExtractor(self.config_path)
        output_file = self.temp_dir / "output.ttl"
        graph = extractor.extract(self.input_dir, output_file)
        
        # 占位实现应该生成Standard实例
        standards = list(graph.subjects(RDF.type, URIRef("http://huyanzhao.org/ontology/hfsco/extension#Standard")))
        assert len(standards) >= 1


class TestPipelineIntegration:
    """管线集成测试"""
    
    def test_full_extract_pipeline(self):
        """测试完整抽取管线"""
        from pipeline.extract.main import main
        import sys
        
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir = Path(tmpdir)
            input_dir = tmpdir / "raw"
            output_dir = tmpdir / "interim"
            input_dir.mkdir()
            (input_dir / "text").mkdir()
            (input_dir / "structured").mkdir()
            (input_dir / "standards").mkdir()
            
            # 创建测试数据
            (input_dir / "text" / "test.txt").write_text("元运龙脉穴场", encoding="utf-8")
            (input_dir / "structured" / "catalog.csv").write_text(
                "case_id,case_name,case_type,case_location,core_theory,core_data_indicator,core_outcome,status\n"
                "CASE-001,测试,类型,地点,理论,指标,结果,✅ 落地",
                encoding="utf-8"
            )
            
            # 运行管线
            sys.argv = [
                "extract.py",
                "--config", "E:/胡焱照/fengshui-platform/ontology-builder/config/namespaces.yaml",
                "--input", str(input_dir),
                "--output", str(output_dir),
                "--source-type", "all"
            ]
            main()
            
            # 验证输出
            assert (output_dir / "text_extracted.ttl").exists()
            assert (output_dir / "structured_extracted.ttl").exists()
            assert (output_dir / "standards_extracted.ttl").exists()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])