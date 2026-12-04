#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试固件
"""

import pytest
from pathlib import Path
from rdflib import Graph, URIRef, Literal, RDF, RDFS, OWL, XSD


@pytest.fixture
def sample_graph():
    """基础测试图"""
    g = Graph()
    g.parse(data="""
@prefix hfsco: <http://huyanzhao.org/ontology/hfsco#> .
@prefix hfsco-yj: <http://huyanzhao.org/ontology/hfsco/yijing#> .
@prefix hfsco-geo: <http://huyanzhao.org/ontology/hfsco/geography#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .

hfsco:TestEntity a owl:Class ;
    rdfs:label "测试实体"@zh ;
    rdfs:comment "测试用实体"@zh .

hfsco:TestProcess a owl:Class ;
    rdfs:label "测试过程"@zh ;
    rdfs:subClassOf hfsco:FengShuiProcess .

hfsco:hasTestProperty a owl:ObjectProperty ;
    rdfs:label "测试属性"@zh ;
    rdfs:domain hfsco:TestEntity ;
    rdfs:range hfsco:TestEntity .

hfsco:test-instance a owl:NamedIndividual ;
    rdfs:label "测试实例"@zh ;
    a hfsco:TestEntity .
""", format="turtle")
    return g


@pytest.fixture
def sample_yijing_graph():
    """易学时空领域测试图"""
    g = Graph()
    g.parse(data="""
@prefix hfsco-yj: <http://huyanzhao.org/ontology/hfsco/yijing#> .
@prefix hfsco: <http://huyanzhao.org/ontology/hfsco#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .

hfsco-yj:YuanYun a owl:Class ;
    rdfs:label "元运"@zh ;
    rdfs:subClassOf hfsco:FengShuiProcess .

hfsco-yj:XueChang a owl:Class ;
    rdfs:label "穴场"@zh ;
    rdfs:subClassOf hfsco:FengShuiEntity .

hfsco-yj:faces a owl:ObjectProperty ;
    rdfs:domain hfsco-yj:XueChang ;
    rdfs:range hfsco-yj:ErShiSiShan .
""", format="turtle")
    return g


@pytest.fixture
def sample_geography_graph():
    """地理环境领域测试图"""
    g = Graph()
    g.parse(data="""
@prefix hfsco-geo: <http://huyanzhao.org/ontology/hfsco/geography#> .
@prefix hfsco: <http://huyanzhao.org/ontology/hfsco#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix geosparql: <http://www.opengis.net/ont/geosparql#> .

hfsco-geo:Landform a owl:Class ;
    rdfs:label "地形单元"@zh ;
    rdfs:subClassOf geosparql:Feature .

hfsco-geo:Mountain a owl:Class ;
    rdfs:label "山体"@zh ;
    rdfs:subClassOf hfsco-geo:Landform .

hfsco-geo:River a owl:Class ;
    rdfs:label "河流"@zh ;
    rdfs:subClassOf hfsco-geo:HydrologyFeature .

hfsco-geo:flowsInto a owl:ObjectProperty ;
    rdfs:domain hfsco-geo:HydrologyFeature ;
    rdfs:range hfsco-geo:HydrologyFeature .
""", format="turtle")
    return g


@pytest.fixture
def config_path():
    """配置文件路径"""
    return str(Path(__file__).resolve().parents[2] / "config" / "namespaces.yaml")


@pytest.fixture
def shapes_dir():
    """SHACL形状目录"""
    return str(Path(__file__).resolve().parents[2] / "config" / "shacl_shapes")


@pytest.fixture
def temp_dir():
    """临时目录"""
    import tempfile
    from pathlib import Path
    return Path(tempfile.mkdtemp())


@pytest.fixture
def sample_csv_catalog():
    """示例案例目录CSV"""
    return """case_id,case_name,case_type,case_location,core_theory,core_data_indicator,core_outcome,status
CASE-001,龙川古村落保护,古村落保护,安徽绩溪,龙脉穴场砂水朝案水口,GIS模型/实地勘测,获国家级奖项,✅ 落地
CASE-002,雄安新区规划,国土空间规划,河北雄安,易学时空观/生态廊道,GIS模型/生态指标,写入规划文本,✅ 落地"""


@pytest.fixture
def sample_yaml_inventory():
    """示例资产清单YAML"""
    return """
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


# 常量定义
NAMESPACES = {
    'hfsco': 'http://huyanzhao.org/ontology/hfsco#',
    'hfsco-yj': 'http://huyanzhao.org/ontology/hfsco/yijing#',
    'hfsco-geo': 'http://huyanzhao.org/ontology/hfsco/geography#',
    'hfsco-eco': 'http://huyanzhao.org/ontology/hfsco/ecology#',
    'hfsco-act': 'http://huyanzhao.org/ontology/hfsco/actuarial#',
    'hfsco-ext': 'http://huyanzhao.org/ontology/hfsco/extension#',
    'bfo': 'http://purl.obolibrary.org/obo/bfo/2.0#',
    'dul': 'http://www.ontologydesignpatterns.org/ont/dul/DUL.owl#',
    'sosa': 'http://www.w3.org/ns/sosa/',
    'ssn': 'http://www.w3.org/ns/ssn/',
    'geosparql': 'http://www.opengis.net/ont/geosparql#',
    'geo': 'http://www.opengis.net/ont/geo#',
    'prov': 'http://www.w3.org/ns/prov#',
    'skos': 'http://www.w3.org/2004/02/skos/core#',
    'shacl': 'http://www.w3.org/ns/shacl#',
    'xsd': 'http://www.w3.org/2001/XMLSchema#',
    'rdf': 'http://www.w3.org/1999/02/22-rdf-syntax-ns#',
    'rdfs': 'http://www.w3.org/2000/01/rdf-schema#',
    'owl': 'http://www.w3.org/2002/07/owl#',
    'dcterms': 'http://purl.org/dc/terms/',
}


def create_test_ontology() -> Graph:
    """创建标准测试本体"""
    g = Graph()
    g.parse(data=f"""
@prefix hfsco: <http://huyanzhao.org/ontology/hfsco#> .
@prefix hfsco-yj: <http://huyanzhao.org/ontology/hfsco/yijing#> .
@prefix hfsco-geo: <http://huyanzhao.org/ontology/hfsco/geography#> .
@prefix hfsco-eco: <http://huyanzhao.org/ontology/hfsco/ecology#> .
@prefix hfsco-act: <http://huyanzhao.org/ontology/hfsco/actuarial#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

hfsco:TestEntity a owl:Class ;
    rdfs:label "测试实体"@zh ;
    rdfs:comment "测试用实体"@zh .

hfsco:TestProcess a owl:Class ;
    rdfs:label "测试过程"@zh ;
    rdfs:subClassOf hfsco:FengShuiProcess .

hfsco:TestQuality a owl:Class ;
    rdfs:label "测试质量"@zh ;
    rdfs:subClassOf hfsco:FengShuiQuality .

hfsco:hasTestProperty a owl:ObjectProperty ;
    rdfs:label "测试属性"@zh ;
    rdfs:domain hfsco:TestEntity ;
    rdfs:range hfsco:TestEntity .

hfsco:hasTestDataProperty a owl:DatatypeProperty ;
    rdfs:label "测试数据属性"@zh ;
    rdfs:domain hfsco:TestEntity ;
    rdfs:range xsd:string .

hfsco:test-instance-001 a owl:NamedIndividual ;
    rdfs:label "测试实例001"@zh ;
    a hfsco:TestEntity ;
    hfsco:hasTestProperty hfsco:test-instance-002 ;
    hfsco:hasTestDataProperty "测试值" .

hfsco:test-instance-002 a owl:NamedIndividual ;
    rdfs:label "测试实例002"@zh ;
    a hfsco:TestEntity .
""", format="turtle")
    return g