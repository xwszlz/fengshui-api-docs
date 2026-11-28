# 核心类层级

> 本页面展示 HFSCO 核心类的层级关系及 BFO 对齐情况。

---

## 核心类层级图

```mermaid
classDiagram
    class FengShuiEntity {
        +hasCoordinate: string
        +hasElevation: decimal
        +hasTimeRange: string
        +hasAuspiciousnessLevel: string
    }
    
    class FengShuiProcess {
        +hasTimeRange: string
        +hasQuality: FengShuiQuality
    }
    
    class FengShuiQuality {
        +hasAuspiciousnessLevel: string
    }
    
    class FengShuiRole {
    }
    
    class FengShuiSite {
        +hasCoordinate: string
        +hasElevation: decimal
    }
    
    FengShuiEntity <|-- FengShuiProcess
    FengShuiEntity <|-- FengShuiQuality
    FengShuiEntity <|-- FengShuiRole
    FengShuiEntity <|-- FengShuiSite
    
    %% BFO 对齐
    FengShuiEntity --|> BFO:Entity
    FengShuiProcess --|> BFO:Process
    FengShuiQuality --|> BFO:Quality
    FengShuiRole --|> BFO:Role
    FengShuiSite --|> BFO:Site
    FengShuiSite --|> GeoSPARQL:Feature
```

---

## 核心类详情

| 类 | 标签(中/英) | BFO 对齐 | 关键属性 |
|------|-------------|----------|----------|
| `FengShuiEntity` | 风水实体 / Feng Shui Entity | `bfo:Entity` | hasCoordinate, hasElevation, hasTimeRange, hasAuspiciousnessLevel |
| `FengShuiProcess` | 风水过程 / Feng Shui Process | `bfo:Process` | hasTimeRange, hasQuality |
| `FengShuiQuality` | 风水质量 / Feng Shui Quality | `bfo:Quality` | hasAuspiciousnessLevel |
| `FengShuiRole` | 风水角色 / Feng Shui Role | `bfo:Role` | - |
| `FengShuiSite` | 风水场所 / Feng Shui Site | `bfo:Site` + `geosparql:Feature` | hasCoordinate, hasElevation |

---

## 层级统计

| 指标 | 数值 |
|------|------|
| 核心类数 | 5 |
| 最大深度 | 2 |
| 叶子类 | 0 (均为根类) |
| BFO 直接对齐 | 5/5 (100%) |

---

## SPARQL 查询

```sparql
PREFIX hfsco: <http://huyanzhao.org/ontology/hfsco#>
PREFIX bfo: <http://purl.obolibrary.org/obo/bfo/2.0#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?class ?label ?bfoAlignment WHERE {
    ?class a owl:Class .
    ?class rdfs:label ?label .
    FILTER (STRSTARTS(STR(?class), "http://huyanzhao.org/ontology/hfsco#"))
    OPTIONAL {
        ?class rdfs:subClassOf ?bfoAlignment .
        FILTER (STRSTARTS(STR(?bfoAlignment), "http://purl.obolibrary.org/obo/bfo/2.0#"))
    }
}
ORDER BY ?class
```