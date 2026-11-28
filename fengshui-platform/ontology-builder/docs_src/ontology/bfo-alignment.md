# BFO 对齐详情

> 详细记录 HFSCO 核心类与 BFO 2.0 的对齐映射关系。

---

## 对齐矩阵

| HFSCO 类 | BFO 2.0 类 | 对齐类型 | 说明 |
|----------|------------|----------|------|
| `hfsco:FengShuiEntity` | `bfo:Entity` | `rdfs:subClassOf` | 所有风水实体的根类，对齐 BFO 实体 |
| `hfsco:FengShuiProcess` | `bfo:Process` | `rdfs:subClassOf` | 风水推演、布局、调整等过程 |
| `hfsco:FengShuiQuality` | `bfo:Quality` | `rdfs:subClassOf` | 吉凶、旺衰、气场等内在质量 |
| `hfsco:FengShuiRole` | `bfo:Role` | `rdfs:subClassOf` | 龙脉、穴场、砂、水等角色 |
| `hfsco:FengShuiSite` | `bfo:Site` | `rdfs:subClassOf` | 具有地理边界的风水场所 |
| `hfsco:FengShuiSite` | `geosparql:Feature` | `rdfs:subClassOf` | 同时是 GeoSPARQL 空间要素 |

---

## 对齐原则

1. **单一继承**: 每个核心类仅对齐一个 BFO 顶层类
2. **语义保真**: 确保 HFSCO 类的语义完全包含于对应 BFO 类
3. **可推理**: 支持通过 BFO 公理进行跨本体推理

---

## 领域类 BFO 对齐统计

| 领域 | 类总数 | 显式 BFO 对齐 | 继承对齐 | 对齐率 |
|------|--------|--------------|----------|--------|
| 核心 | 5 | 5 | 0 | 100% |
| 易学时空 | 74 | 74 | 0 | 100% |
| 地理环境 | 21 | 21 | 0 | 100% |
| 人文生态 | 11 | 11 | 0 | 100% |
| 精算生存 | 14 | 14 | 0 | 100% |
| **总计** | **125** | **125** | **0** | **100%** |

> 注: 所有自定义类均显式声明 `rdfs:subClassOf bfo:X`，无依赖推理的继承对齐。

---

## SHACL 验证规则

```turtle
hfsco:EntityHierarchyAlignment a shacl:NodeShape ;
    shacl:targetClass hfsco:FengShuiEntity ;
    shacl:property [
        shacl:path rdfs:subClassOf ;
        shacl:hasValue bfo:Entity ;
        shacl:message "所有风水实体必须直接或间接是 bfo:Entity 的子类"@zh ;
    ] .

hfsco:ProcessHierarchyAlignment a shacl:NodeShape ;
    shacl:targetClass hfsco:FengShuiProcess ;
    shacl:property [
        shacl:path rdfs:subClassOf ;
        shacl:hasValue bfo:Process ;
        shacl:message "所有风水过程必须直接或间接是 bfo:Process 的子类"@zh ;
    ] .

hfsco:QualityHierarchyAlignment a shacl:NodeShape ;
    shacl:targetClass hfsco:FengShuiQuality ;
    shacl:property [
        shacl:path rdfs:subClassOf ;
        shacl:hasValue bfo:Quality ;
        shacl:message "所有风水质量必须直接或间接是 bfo:Quality 的子类"@zh ;
    ] .

hfsco:RoleHierarchyAlignment a shacl:NodeShape ;
    shacl:targetClass hfsco:FengShuiRole ;
    shacl:property [
        shacl:path rdfs:subClassOf ;
        shacl:hasValue bfo:Role ;
        shacl:message "所有风水角色必须直接或间接是 bfo:Role 的子类"@zh ;
    ] .

hfsco:SiteHierarchyAlignment a shacl:NodeShape ;
    shacl:targetClass hfsco:FengShuiSite ;
    shacl:property [
        shacl:path rdfs:subClassOf ;
        shacl:hasValue bfo:Site ;
        shacl:message "所有风水场所必须直接或间接是 bfo:Site 的子类"@zh ;
    ] ;
    shacl:property [
        shacl:path rdfs:subClassOf ;
        shacl:hasValue geosparql:Feature ;
        shacl:message "所有风水场所必须直接或间接是 geosparql:Feature 的子类"@zh ;
    ] .
```

---

## SPARQL 验证查询

```sparql
PREFIX hfsco: <http://huyanzhao.org/ontology/hfsco#>
PREFIX bfo: <http://purl.obolibrary.org/obo/bfo/2.0#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

# 检查所有类的 BFO 对齐情况
SELECT ?class ?label ?bfoClass WHERE {
    ?class a owl:Class .
    ?class rdfs:label ?label .
    FILTER (STRSTARTS(STR(?class), "http://huyanzhao.org/ontology/hfsco"))
    OPTIONAL {
        ?class rdfs:subClassOf ?bfoClass .
        FILTER (STRSTARTS(STR(?bfoClass), "http://purl.obolibrary.org/obo/bfo/2.0#"))
    }
}
ORDER BY ?class
```

---

## 已知问题

1. **实例级 SHACL 检查**: 当前 SHACL 形状在实例上检查 `rdfs:subClassOf bfo:Entity`，但实例没有该三元组。需在转换管线中为实例添加显式 `rdfs:subClassOf` 声明。

2. **GeoSPARQL 合规**: `FengShuiSite` 同时对齐 `bfo:Site` 和 `geosparql:Feature`，但地理子类需显式对齐 `geosparql:Feature`。

3. **跨领域类**: 部分类如 `hfsco-eco:Settlement` 同时属于生态和地理领域，需双重对齐。