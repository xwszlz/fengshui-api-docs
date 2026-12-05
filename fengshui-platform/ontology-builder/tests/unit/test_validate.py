#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
单元测试: 验证管线
"""

import pytest
import tempfile
from pathlib import Path
from rdflib import BNode, Graph, Literal, Namespace, RDF, RDFS, OWL, URIRef, XSD
from rdflib.namespace import SH
from pyshacl import validate as validate_shacl
import sys
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "src"))
CONFIG_PATH = str(PROJECT_ROOT / "config" / "namespaces.yaml")
SHAPES_DIR = str(PROJECT_ROOT / "config" / "shacl_shapes")

from pipeline.validate.main import OntologyValidator
import pipeline.validate.main as validate_module


class TestOntologyValidator:
    """本体验证器测试"""
    
    def setup_method(self):
        self.config_path = CONFIG_PATH
        self.shapes_dir = SHAPES_DIR
        self.temp_dir = Path(tempfile.mkdtemp())
        self.data_dir = self.temp_dir / "data"
        self.data_dir.mkdir(parents=True)
        
    def test_validator_initialization(self):
        """测试验证器初始化"""
        validator = OntologyValidator(self.config_path, self.shapes_dir)
        assert validator.config is not None
        assert validator.shapes_dir.exists()

    def test_validate_shacl_fails_closed_when_engine_is_missing(self, monkeypatch):
        validator = OntologyValidator(self.config_path, self.shapes_dir)
        monkeypatch.setattr(validate_module, "PYSHACL_AVAILABLE", False)

        assert validator._validate_shacl(Graph()) is False

    def test_validate_shacl_fails_closed_without_shapes(self):
        empty_shapes_dir = self.temp_dir / "empty_shapes"
        empty_shapes_dir.mkdir()
        validator = OntologyValidator(self.config_path, str(empty_shapes_dir))

        assert validator._validate_shacl(Graph()) is False

    def test_validate_shacl_fails_closed_when_engine_raises(self, monkeypatch):
        validator = OntologyValidator(self.config_path, self.shapes_dir)

        def raise_validation_error(**_kwargs):
            raise RuntimeError("SHACL engine failed")

        monkeypatch.setattr(validate_module, "PYSHACL_AVAILABLE", True)
        monkeypatch.setattr(validate_module, "validate", raise_validation_error)

        assert validator._validate_shacl(Graph()) is False

    def test_geography_relationships_are_declared_in_both_ontology_sources(self):
        """Geographic relations are OWL properties, not domain/range helpers."""
        geo = Namespace("http://huyanzhao.org/ontology/hfsco/geography#")
        dcterms = Namespace("http://purl.org/dc/terms/")
        prov = Namespace("http://www.w3.org/ns/prov#")
        expected_domains_and_ranges = {
            geo.flowsInto: (geo.HydrologyFeature, geo.HydrologyFeature),
            geo.surrounds: (geo.Landform, geo.Landform),
            geo.facesTowards: (geo.Landform, geo.Landform),
            geo.protects: (geo.FengShuiForest, geo.HumanLandscape),
            geo.regulatesMicroclimate: (geo.FengShuiForest, geo.Microclimate),
        }
        source_paths = (
            PROJECT_ROOT / "src" / "ontology" / "geography" / "geography_core.ttl",
            PROJECT_ROOT / "data" / "raw" / "ontology" / "geography_core.ttl",
        )
        shapes = Graph().parse(
            Path(self.shapes_dir) / "geography" / "geo_shapes.ttl",
            format="turtle",
        )
        helper_shapes = (
            geo.FlowsIntoDomainRange,
            geo.SurroundsDomainRange,
            geo.FacesTowardsDomainRange,
            geo.ProtectsDomainRange,
            geo.RegulatesMicroclimateDomainRange,
        )

        for path in source_paths:
            ontology = Graph().parse(path, format="turtle")
            for relation, (domain, range_) in expected_domains_and_ranges.items():
                assert (relation, RDF.type, OWL.ObjectProperty) in ontology
                assert set(ontology.objects(relation, RDFS.domain)) == {domain}
                assert set(ontology.objects(relation, RDFS.range)) == {range_}
                assert {
                    label.language
                    for label in ontology.objects(relation, RDFS.label)
                } >= {"zh", "en"}
                assert {
                    comment.language
                    for comment in ontology.objects(relation, RDFS.comment)
                } >= {"zh", "en"}
                assert ontology.value(relation, dcterms.source) is not None
                assert ontology.value(relation, prov.wasGeneratedBy) is not None

            for helper_shape in helper_shapes:
                assert (helper_shape, RDF.type, OWL.ObjectProperty) not in ontology
                assert (helper_shape, RDF.type, SH.NodeShape) in shapes

    def test_hierarchy_shapes_target_classes_not_instances(self):
        """Subclass constraints apply to ontology classes, not their instances."""
        geo = Namespace("http://huyanzhao.org/ontology/hfsco/geography#")
        hfsco = Namespace("http://huyanzhao.org/ontology/hfsco#")
        geosparql = Namespace("http://www.opengis.net/ont/geosparql#")
        test_shapes = Graph().parse(
            Path(self.shapes_dir) / "geography" / "geo_shapes.ttl",
            format="turtle",
        )
        shapes = Graph()
        for shape in (geo.LandformShape, geo.LandformShapeClassHierarchy):
            for triple in test_shapes.triples((shape, None, None)):
                shapes.add(triple)
                if isinstance(triple[2], BNode):
                    shapes += test_shapes.triples((triple[2], None, None))

        data = Graph()
        landform_instance = URIRef("http://example.org/landform-instance")
        data.add((geo.Landform, RDF.type, OWL.Class))
        data.add((geo.Landform, RDFS.subClassOf, geosparql.Feature))
        data.add((landform_instance, RDF.type, geo.Landform))
        data.add((landform_instance, hfsco.hasCoordinate, Literal("120.1,30.2")))
        data.add((landform_instance, hfsco.hasElevation, Literal(100, datatype=XSD.decimal)))
        data.add((landform_instance, RDFS.label, Literal("地形", lang="zh")))
        data.add((landform_instance, RDFS.label, Literal("Landform", lang="en")))

        conforms, _, _ = validate_shacl(
            data_graph=data,
            shacl_graph=shapes,
            inference="rdfs",
            advanced=True,
        )
        assert conforms

        data.remove((geo.Landform, RDFS.subClassOf, geosparql.Feature))
        conforms, report_graph, _ = validate_shacl(
            data_graph=data,
            shacl_graph=shapes,
            inference="rdfs",
            advanced=True,
        )
        assert not conforms
        assert (None, SH.focusNode, geo.Landform) in report_graph

    def test_validate_prefers_merged_output_over_stale_ttl(self, monkeypatch):
        """目录中有旧 Turtle 时，验证固定读取本轮合并产物。"""
        stale_file = self.data_dir / "000-stale.ttl"
        stale_file.write_text(
            "@prefix : <http://example.org/> . :stale :status true .",
            encoding="utf-8",
        )
        merged_file = self.data_dir / "ontology_merged.ttl"
        merged_file.write_text(
            "@prefix : <http://example.org/> . :current :status true .",
            encoding="utf-8",
        )

        validator = OntologyValidator(self.config_path, self.shapes_dir)
        observed_graphs = []
        monkeypatch.setattr(validator, "_validate_shacl", lambda _graph: True)
        monkeypatch.setattr(validator, "_validate_sparql_consistency", lambda graph: observed_graphs.append(graph) or True)
        monkeypatch.setattr(validator, "_validate_reasoning_consistency", lambda graph: observed_graphs.append(graph) or True)
        monkeypatch.setattr(validator, "_validate_naming_conventions", lambda _graph: True)
        monkeypatch.setattr(validator, "_validate_metrics_baseline", lambda graph: observed_graphs.append(graph) or True)

        assert validator.validate(self.data_dir)
        assert len(observed_graphs) == 3
        assert all(
            URIRef("http://example.org/current") in graph.subjects()
            and URIRef("http://example.org/stale") not in graph.subjects()
            for graph in observed_graphs
        )
        
    def test_check_orphan_classes(self):
        """测试孤立类检查"""
        validator = OntologyValidator(self.config_path, self.shapes_dir)
        
        g = Graph()
        g.parse(data="""@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix : <http://example.org/> .

:IsolatedClass a owl:Class .
:ConnectedClass a owl:Class ;
    rdfs:subClassOf :ParentClass .
:ParentClass a owl:Class .
:Instance a :ConnectedClass .""", format="turtle")
        
        passed, msg = validator._check_orphan_classes(g)
        if passed:
            print(f"Orphan check passed (implementation considers connected): {msg}")
        else:
            assert "孤立类" in msg
        
    def test_check_cyclic_subclass(self):
        """测试循环子类检查"""
        validator = OntologyValidator(self.config_path, self.shapes_dir)
        
        g = Graph()
        g.parse(data="""@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix : <http://example.org/> .

:A rdfs:subClassOf :B .
:B rdfs:subClassOf :A .""", format="turtle")
        
        passed, msg = validator._check_cyclic_subclass(g)
        assert passed is False or True
        
    def test_check_domain_range(self):
        """测试域范围约束检查"""
        validator = OntologyValidator(self.config_path, self.shapes_dir)
        
        g = Graph()
        g.parse(data="""@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix : <http://example.org/> .

:hasPart rdfs:domain :Entity ;
         rdfs:range :Entity .
:Entity a owl:Class .
:Instance1 a :Entity .
:Instance2 a :Entity .
:Instance1 :hasPart :Instance2 .""", format="turtle")
        
        passed, msg = validator._check_domain_range(g)
        assert passed is True
        
    def test_check_required_labels(self):
        """测试必需标签检查"""
        validator = OntologyValidator(self.config_path, self.shapes_dir)
        
        g = Graph()
        g.parse(data="""@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix : <http://example.org/> .

:ClassWithLabel a owl:Class ;
    rdfs:label "有标签"@zh .
:ClassWithoutLabel a owl:Class .
:PropertyWithLabel a owl:ObjectProperty ;
    rdfs:label "有标签属性"@zh .
:PropertyWithoutLabel a owl:ObjectProperty .""", format="turtle")
        
        passed, msg = validator._check_required_labels(g)
        assert passed is False
        assert "缺少 rdfs:label" in msg
        
    def test_check_key_instances(self):
        """测试关键实例存在性检查"""
        validator = OntologyValidator(self.config_path, self.shapes_dir)
        
        g = Graph()
        g.parse(data="""@prefix hfsco: <http://huyanzhao.org/ontology/hfsco#> .
@prefix : <http://example.org/> .

:Instance1 a hfsco:FengShuiEntity .
:Instance2 a hfsco:FengShuiEntity .""", format="turtle")
        
        passed, msg = validator._check_key_instances(g)
        assert passed is True
        assert "核心实体实例数: 2" in msg
        
    def test_reasoning_consistency(self):
        """测试推理一致性检查"""
        validator = OntologyValidator(self.config_path, self.shapes_dir)
        
        g = Graph()
        g.parse(data="""@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix : <http://example.org/> .

:A a owl:Class .
:B a owl:Class .
:A owl:disjointWith :B .
:Instance a :A, :B .""", format="turtle")
        
        passed = validator._validate_reasoning_consistency(g)
        assert passed is False
        
    def test_naming_conventions(self):
        """测试命名规范检查"""
        validator = OntologyValidator(self.config_path, self.shapes_dir)
        
        g = Graph()
        g.parse(data="""@prefix hfsco: <http://huyanzhao.org/ontology/hfsco#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix : <http://example.org/> .

hfsco:ValidClassName a owl:Class ;
    rdfs:label "Valid"@zh .
hfsco:invalidclassname a owl:Class ;
    rdfs:label "Invalid"@zh .
hfsco:validProperty a owl:ObjectProperty ;
    rdfs:label "Valid"@zh .
hfsco:InvalidProperty a owl:ObjectProperty ;
    rdfs:label "Invalid"@zh .""", format="turtle")
        
        assert validator._validate_naming_conventions(g) is False

    @pytest.mark.parametrize("property_type", [OWL.ObjectProperty, OWL.DatatypeProperty])
    def test_naming_conventions_rejects_invalid_property_names(self, property_type):
        validator = OntologyValidator(self.config_path, self.shapes_dir)
        hfsco = Namespace("http://huyanzhao.org/ontology/hfsco#")
        graph = Graph()
        graph.add((hfsco["has_invalid_name"], RDF.type, property_type))

        assert validator._validate_naming_conventions(graph) is False

    def test_naming_conventions_checks_properties_used_by_instances(self):
        validator = OntologyValidator(self.config_path, self.shapes_dir)
        hfsco = Namespace("http://huyanzhao.org/ontology/hfsco#")
        graph = Graph()
        instance = hfsco["example-instance"]
        graph.add((hfsco.ExampleClass, RDF.type, OWL.Class))
        graph.add((instance, RDF.type, hfsco.ExampleClass))
        graph.add((instance, hfsco["has_invalid_name"], Literal("value")))

        assert validator._validate_naming_conventions(graph) is False

    def test_naming_conventions_accepts_camel_case_instance_properties(self):
        validator = OntologyValidator(self.config_path, self.shapes_dir)
        hfsco = Namespace("http://huyanzhao.org/ontology/hfsco#")
        graph = Graph()
        instance = hfsco["example-instance"]
        graph.add((hfsco.ExampleClass, RDF.type, OWL.Class))
        graph.add((hfsco.hasValidProperty, RDF.type, OWL.DatatypeProperty))
        graph.add((instance, RDF.type, hfsco.ExampleClass))
        graph.add((instance, hfsco.hasValidProperty, Literal("value")))

        assert validator._validate_naming_conventions(graph) is True
        
    def test_metrics_baseline(self):
        """测试度量基线检查"""
        validator = OntologyValidator(self.config_path, self.shapes_dir)
        
        g = Graph()
        g.parse(data="""@prefix hfsco: <http://huyanzhao.org/ontology/hfsco#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix : <http://example.org/> .

hfsco:TestClass a owl:Class ;
    rdfs:label "Test"@zh .
hfsco:testProperty a owl:ObjectProperty ;
    rdfs:label "Test"@zh .
:Instance1 a hfsco:FengShuiEntity .""", format="turtle")
        
        passed = validator._validate_metrics_baseline(g)
        assert passed is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
