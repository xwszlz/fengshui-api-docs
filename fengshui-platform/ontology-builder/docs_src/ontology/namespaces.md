# 命名空间规范

## 前缀声明

所有本体文件、SPARQL 查询、实例数据必须使用标准前缀：

```turtle
@prefix hfsco:     <http://huyanzhao.org/ontology/hfsco#> .
@prefix hfsco-yj:  <http://huyanzhao.org/ontology/hfsco/yijing#> .
@prefix hfsco-geo: <http://huyanzhao.org/ontology/hfsco/geography#> .
@prefix hfsco-eco: <http://huyanzhao.org/ontology/hfsco/ecology#> .
@prefix hfsco-act: <http://huyanzhao.org/ontology/hfsco/actuarial#> .
@prefix hfsco-ext: <http://huyanzhao.org/ontology/hfsco/extension#> .

@prefix bfo:       <http://purl.obolibrary.org/obo/bfo/2.0#> .
@prefix dul:       <http://www.ontologydesignpatterns.org/ont/dul/DUL.owl#> .
@prefix sosa:      <http://www.w3.org/ns/sosa/> .
@prefix ssn:       <http://www.w3.org/ns/ssn/> .
@prefix geosparql: <http://www.opengis.net/ont/geosparql#> .
@prefix geo:       <http://www.opengis.net/ont/geo#> .
@prefix prov:      <http://www.w3.org/ns/prov#> .
@prefix skos:      <http://www.w3.org/2004/02/skos/core#> .
@prefix shacl:     <http://www.w3.org/ns/shacl#> .
@prefix xsd:       <http://www.w3.org/2001/XMLSchema#> .
@prefix rdf:       <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs:      <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl:       <http://www.w3.org/2002/07/owl#> .
@prefix dcterms:   <http://purl.org/dc/terms/> .
```

---

## 命名空间分区

| 前缀 | IRI | 用途 | 维护者 |
|------|-----|------|--------|
| `hfsco` | `http://huyanzhao.org/ontology/hfsco#` | 核心上层本体 | 本体工程团队 |
| `hfsco-yj` | `http://huyanzhao.org/ontology/hfsco/yijing#` | 易学时空领域 | 易学专家组 |
| `hfsco-geo` | `http://huyanzhao.org/ontology/hfsco/geography#` | 地理环境领域 | GIS 团队 |
| `hfsco-eco` | `http://huyanzhao.org/ontology/hfsco/ecology#` | 人文生态领域 | 生态/人类学团队 |
| `hfsco-act` | `http://huyanzhao.org/ontology/hfsco/actuarial#` | 精算生存领域 | 精算团队 |
| `hfsco-ext` | `http://huyanzhao.org/ontology/hfsco/extension#` | 扩展/实例/案例 | 应用团队 |

---

## IRI 构造规则

### 类 IRI
```
{hfsco|hfsco-yj|hfsco-geo|hfsco-eco|hfsco-act}:{PascalCase类名}
```
示例: `hfsco:FengShuiEntity`, `hfsco-yj:XueChang`, `hfsco-act:ChineseGrimAge`

### 对象属性 IRI
```
{hfsco|hfsco-yj|hfsco-geo|hfsco-eco|hfsco-act}:{camelCase动词开头}
```
示例: `hfsco:hasPart`, `hfsco-yj:faces`, `hfsco-geo:flowsInto`

### 数据属性 IRI
```
{hfsco|hfsco-yj|hfsco-geo|hfsco-eco|hfsco-act}:{camelCase名词开头}
```
示例: `hfsco:hasCoordinate`, `hfsco-yj:hasAuspiciousnessLevel`, `hfsco-act:hasCIndex`

### 实例 IRI
```
{hfsco|hfsco-yj|hfsco-geo|hfsco-eco|hfsco-act|hfsco-ext}:{kebab-case}
```
示例: `hfsco-yj:xue-chang-longchuan`, `hfsco-ext:case-longchuan-001`

### 扩展实例 IRI (案例、资产、标准)
```
hfsco-ext:{类型前缀}-{kebab-case}
```
| 类型 | 前缀 | 示例 |
|------|------|------|
| CaseStudy | `case` | `hfsco-ext:case-longchuan-001` |
| DataAsset | `asset` | `hfsco-ext:asset-fieldnotes-001` |
| Standard | `std` | `hfsco-ext:std-gb-t-12345` |

---

## 禁用/废弃命名空间

| 前缀 | 状态 | 替代方案 |
|------|------|----------|
| `fengshui:` | ❌ 废弃 | 使用 `hfsco:` |
| `yijing:` | ❌ 废弃 | 使用 `hfsco-yj:` |
| `geo:` (自定义) | ❌ 废弃 | 使用 `hfsco-geo:` 或 `geosparql:` |
| `act:` | ❌ 废弃 | 使用 `hfsco-act:` |

---

## SPARQL 查询中使用

```sparql
PREFIX hfsco:     <http://huyanzhao.org/ontology/hfsco#>
PREFIX hfsco-yj:  <http://huyanzhao.org/ontology/hfsco/yijing#>
PREFIX hfsco-geo: <http://huyanzhao.org/ontology/hfsco/geography#>
PREFIX hfsco-eco: <http://huyanzhao.org/ontology/hfsco/ecology#>
PREFIX hfsco-act: <http://huyanzhao.org/ontology/hfsco/actuarial#>
PREFIX hfsco-ext: <http://huyanzhao.org/ontology/hfsco/extension#>
PREFIX bfo:       <http://purl.obolibrary.org/obo/bfo/2.0#>
PREFIX geosparql: <http://www.opengis.net/ont/geosparql#>
PREFIX prov:      <http://www.w3.org/ns/prov#>
PREFIX dcterms:   <http://purl.org/dc/terms/>
PREFIX rdfs:      <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl:       <http://www.w3.org/2002/07/owl#>
PREFIX xsd:       <http://www.w3.org/2001/XMLSchema#>
```

---

## 配置文件 (namespaces.yaml)

```yaml
prefixes:
  hfsco: "http://huyanzhao.org/ontology/hfsco#"
  hfsco-yj: "http://huyanzhao.org/ontology/hfsco/yijing#"
  hfsco-geo: "http://huyanzhao.org/ontology/hfsco/geography#"
  hfsco-eco: "http://huyanzhao.org/ontology/hfsco/ecology#"
  hfsco-act: "http://huyanzhao.org/ontology/hfsco/actuarial#"
  hfsco-ext: "http://huyanzhao.org/ontology/hfsco/extension#"
  bfo: "http://purl.obolibrary.org/obo/bfo/2.0#"
  dul: "http://www.ontologydesignpatterns.org/ont/dul/DUL.owl#"
  sosa: "http://www.w3.org/ns/sosa/"
  ssn: "http://www.w3.org/ns/ssn/"
  geosparql: "http://www.opengis.net/ont/geosparql#"
  geo: "http://www.opengis.net/ont/geo#"
  prov: "http://www.w3.org/ns/prov#"
  skos: "http://www.w3.org/2004/02/skos/core#"
  shacl: "http://www.w3.org/ns/shacl#"
  xsd: "http://www.w3.org/2001/XMLSchema#"
  rdf: "http://www.w3.org/1999/02/22-rdf-syntax-ns#"
  rdfs: "http://www.w3.org/2000/01/rdf-schema#"
  owl: "http://www.w3.org/2002/07/owl#"
  dcterms: "http://purl.org/dc/terms/"
```

---

## 验证规则 (SHACL)

```turtle
hfsco:NamespaceCompliance a shacl:NodeShape ;
    shacl:targetClass owl:Class ;
    shacl:targetClass owl:ObjectProperty ;
    shacl:targetClass owl:DatatypeProperty ;
    shacl:targetClass owl:NamedIndividual ;
    shacl:sparql [
        shacl:message "URI 必须使用允许的命名空间前缀"@zh ;
        shacl:select """
        PREFIX hfsco: <http://huyanzhao.org/ontology/hfsco#>
        PREFIX hfsco-yj: <http://huyanzhao.org/ontology/hfsco/yijing#>
        PREFIX hfsco-geo: <http://huyanzhao.org/ontology/hfsco/geography#>
        PREFIX hfsco-eco: <http://huyanzhao.org/ontology/hfsco/ecology#>
        PREFIX hfsco-act: <http://huyanzhao.org/ontology/hfsco/actuarial#>
        PREFIX hfsco-ext: <http://huyanzhao.org/ontology/hfsco/extension#>
        PREFIX bfo: <http://purl.obolibrary.org/obo/bfo/2.0#>
        SELECT $this WHERE {
            $this a ?type .
            FILTER (?type IN (owl:Class, owl:ObjectProperty, owl:DatatypeProperty, owl:NamedIndividual))
            FILTER (!STRSTARTS(STR($this), 'http://huyanzhao.org/ontology/hfsco'))
            FILTER (!STRSTARTS(STR($this), 'http://purl.obolibrary.org/obo/'))
            FILTER (!STRSTARTS(STR($this), 'http://www.w3.org/ns/'))
            FILTER (!STRSTARTS(STR($this), 'http://www.opengis.net/ont/'))
        }
        """
    ] .
```