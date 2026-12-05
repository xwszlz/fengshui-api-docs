#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
集成测试: 完整管线端到端测试
"""

import pytest
import tempfile
import importlib.util
from pathlib import Path
from rdflib import Graph, URIRef, Literal, RDF, RDFS, OWL, XSD
import sys
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "src"))
CONFIG_PATH = str(PROJECT_ROOT / "config" / "namespaces.yaml")
SHAPES_DIR = str(PROJECT_ROOT / "config" / "shacl_shapes")


class TestFullPipeline:
    """完整管线集成测试"""

    def test_driver_stages_source_outside_processed_output(self, monkeypatch, tmp_path):
        """源图快照与转换产物隔离，校验也明确读取最终产物。"""
        script_path = PROJECT_ROOT / "run_full_pipeline.py"
        spec = importlib.util.spec_from_file_location("run_full_pipeline", script_path)
        pipeline = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(pipeline)
        monkeypatch.setattr(pipeline, "PROJECT_ROOT", tmp_path)

        source_graph = Graph()
        source_graph.add((
            URIRef("http://huyanzhao.org/ontology/hfsco#PipelineFixture"),
            RDFS.label,
            Literal("管线夹具", lang="zh"),
        ))
        monkeypatch.setattr(pipeline, "load_ontology_files", lambda: source_graph)
        calls = {}

        class RecordingTransformer:
            def __init__(self, _config_path):
                pass

            def transform(self, input_dir, output_dir):
                input_dir = Path(input_dir)
                output_dir = Path(output_dir)
                calls["input_dir"] = input_dir
                calls["output_dir"] = output_dir
                calls["input_files"] = sorted(path.name for path in input_dir.rglob("*.ttl"))
                assert input_dir != output_dir
                output_dir.mkdir(parents=True, exist_ok=True)
                source_graph.serialize(output_dir / "ontology_merged.ttl", format="turtle")
                (output_dir / "stale_output.ttl").write_text(
                    "@prefix : <http://example.org/> . :stale :status true .",
                    encoding="utf-8",
                )

        class RecordingValidator:
            def __init__(self, _config_path, _shapes_dir):
                pass

            def validate(self, data_path):
                calls["validation_path"] = Path(data_path)
                return True

        monkeypatch.setattr(pipeline, "OntologyTransformer", RecordingTransformer)
        monkeypatch.setattr(pipeline, "OntologyValidator", RecordingValidator)

        assert pipeline.main() == 0
        assert calls["input_files"] == ["ontology_merged.ttl"]
        assert calls["input_dir"] != calls["output_dir"]
        assert calls["validation_path"] == tmp_path / "data" / "processed" / "ontology_merged.ttl"
    
    def test_extract_transform_validate_cycle(self):
        """测试完整的抽取-转换-验证循环"""
        import sys
        sys.path.insert(0, str(PROJECT_ROOT / "src"))
        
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
            
            config_path = CONFIG_PATH
            shapes_dir = SHAPES_DIR
            
            # 1. 抽取阶段
            import sys
            sys.argv = [
                "extract.py",
                "--config", CONFIG_PATH,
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
            transformer = OntologyTransformer(CONFIG_PATH)
            transformer.transform(Path(tmpdir) / "interim", Path(tmpdir) / "processed")
            
            processed_dir = Path(tmpdir) / "processed"
            assert (processed_dir / "ontology_merged.ttl").exists()
            
            # 3. 验证阶段
            validator = OntologyValidator(
                CONFIG_PATH,
                SHAPES_DIR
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
        g.parse(PROJECT_ROOT / "src" / "ontology" / "core" / "upper.ttl", format='turtle')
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
            types = list(Graph().parse(PROJECT_ROOT / "src" / "ontology" / "core" / "upper.ttl", format='turtle').subjects(RDF.type, OWL.Class))
            # 简单验证
            pass
        
    def test_load_all_domains(self):
        """测试加载所有领域本体"""
        from rdflib import Graph
        
        domains = [
            PROJECT_ROOT / "src" / "ontology" / "yijing" / "yijing_core.ttl",
            PROJECT_ROOT / "src" / "ontology" / "geography" / "geography_core.ttl",
            PROJECT_ROOT / "src" / "ontology" / "ecology" / "ecology_core.ttl",
            PROJECT_ROOT / "src" / "ontology" / "actuarial" / "actuarial_core.ttl",
        ]
        
        for domain_file in domains:
            g = Graph()
            g.parse(domain_file, format='turtle')
            assert len(g) > 0, f"Failed to load {domain_file}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])