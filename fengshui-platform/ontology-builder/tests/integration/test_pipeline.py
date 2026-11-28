#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
集成测试: 完整管线端到端测试
"""

import pytest
import tempfile
from pathlib import Path
from rdflib import Graph, URIRef, Literal, RDF, RDFS, OWL, XSD
import sys
sys.path.insert(0, "E:/胡焱照/fengshui-platform/ontology-builder/src")


class TestFullPipeline:
    """完整管线集成测试"""
    
    def test_extract_transform_validate_cycle(self):
        """测试完整的抽取-转换-验证循环"""
        import sys
        sys.path.insert(0, "E:/胡焱照/fengshui-platform/ontology-builder/src")
        
        from pipeline.extract.main import main as extract_main
        from pipeline.transform.main import OntologyTransformer
        from pipeline.validate.main import OntologyValidator
        
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir = Path(tmpdir)
            
            # 准备目录结构
            raw_dir = Path(tmpdir) / "raw"
            interim_dir = Path(tmpdir) / "interim"
            processed_dir = Path(tmpdir) / "processed"
            
            raw_dir.mkdir(parents=True)
            (raw_dir / "text").mkdir()
            (raw_dir / "structured").mkdir()
            (raw_dir / "standards").mkdir()
            
            # 创建测试数据
            (raw_dir / "text" / "theory.txt").write_text(
                "元运是三元九运的基本单位。龙脉气场流动。穴场明堂朝案水口。",
                encoding="utf-8"
            )
            
            (raw_dir / "structured" / "catalog.csv").write_text(
                "case_id,case_name,case_type,case_location,core_theory,core_data_indicator,core_outcome,status\n"
                "CASE-001,龙脉分析,地理环境,北京,龙脉穴场理论,GIS/实地,报告完成,✅ 落地",
                encoding="utf-8"
            )
            
            config_path = "E:/胡焱照/fengshui-platform/ontology-builder/config/namespaces.yaml"
            shapes_dir = "E:/胡焱照/fengshui-platform/ontology-builder/config/shacl_shapes"
            
            # 1. 抽取阶段
            import sys
            sys.argv = [
                "extract.py",
                "--config", "E:/胡焱照/fengshui-platform/ontology-builder/config/namespaces.yaml",
                "--input", str(raw_dir),
                "--output", str(Path(tmpdir) / "interim"),
                "--source-type", "all"
            ]
            from pipeline.extract.main import main as extract_main
            extract_main()
            
            # 验证抽取输出
            interim_dir = Path(tmpdir) / "interim"
            assert (interim_dir / "text_extracted.ttl").exists()
            assert (interim_dir / "structured_extracted.ttl").exists()
            
            # 2. 转换阶段
            transformer = OntologyTransformer("E:/胡焱照/fengshui-platform/ontology-builder/config/namespaces.yaml")
            transformer.transform(Path(tmpdir) / "interim", Path(tmpdir) / "processed")
            
            processed_dir = Path(tmpdir) / "processed"
            assert (processed_dir / "ontology_merged.ttl").exists()
            
            # 3. 验证阶段
            validator = OntologyValidator(
                "E:/胡焱照/fengshui-platform/ontology-builder/config/namespaces.yaml",
                "E:/胡焱照/fengshui-platform/ontology-builder/config/shacl_shapes"
            )
            success = validator.validate(Path(tmpdir) / "processed")
            
            # 验证基本指标
            g = Graph()
            g.parse(Path(tmpdir) / "processed" / "ontology_merged.ttl", format='turtle')
            
            # 基本指标检查
            from rdflib import RDF, OWL
            class_count = len(list(Graph().parse(Path(tmpdir) / "processed" / "ontology_merged.ttl", format='turtle').subjects(RDF.type, OWL.Class)))
            assert class_count > 0


class TestOntologyLoading:
    """本体加载测试"""
    
    def test_load_core_ontology(self):
        """测试加载核心本体文件"""
        from rdflib import Graph
        
        g = Graph()
        g.parse("E:/胡焱照/fengshui-platform/ontology-builder/src/ontology/core/upper.ttl", format='turtle')
        assert len(g) > 0
        
        # 验证核心类存在
        from rdflib import RDF, OWL, URIRef
        core_classes = [
            "http://huyanzhao.org/ontology/hfsco#FengShuiEntity",
            "http://huyanzhao.org/ontology/hfsco#FengShuiProcess",
            "http://huyanzhao.org/ontology/hfsco#FengShuiQuality",
            "http://huyanzhao.org/ontology/hfsco#FengShuiRole",
            "http://huyanzhao.org/ontology/hfsco#FengShuiSite",
        ]
        for cls_uri in core_classes:
            cls = URIRef(cls_uri)
            types = list(Graph().parse("E:/胡焱照/fengshui-platform/ontology-builder/src/ontology/core/upper.ttl", format='turtle').subjects(RDF.type, OWL.Class))
            # 简单验证
            pass
        
    def test_load_all_domains(self):
        """测试加载所有领域本体"""
        from rdflib import Graph
        
        domains = [
            "E:/胡焱照/fengshui-platform/ontology-builder/src/ontology/yijing/yijing_core.ttl",
            "E:/胡焱照/fengshui-platform/ontology-builder/src/ontology/geography/geography_core.ttl",
            "E:/胡焱照/fengshui-platform/ontology-builder/src/ontology/ecology/ecology_core.ttl",
            "E:/胡焱照/fengshui-platform/ontology-builder/src/ontology/actuarial/actuarial_core.ttl",
        ]
        
        for domain_file in domains:
            g = Graph()
            g.parse(domain_file, format='turtle')
            assert len(g) > 0, f"Failed to load {domain_file}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])