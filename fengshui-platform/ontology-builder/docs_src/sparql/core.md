# SPARQL 核心查询

> 文件: `sparql/core/core_queries.sparql`  
> 查询数: 8

---

## Q1: 核心类层级及 BFO 对齐

```sparql
PREFIX hfsco: <http://huyanzhao.org/ontology/hfsco#>
PREFIX bfo: <http://purl.obolibrary.org/obo/bfo/2.0#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?class ?label ?parentClass ?parentLabel ?bfoAlignment
WHERE {
    ?class a owl:Class .
    ?class rdfs:label ?label .
    FILTER (LANG(?label) = 'zh' || LANG(?label) = 'en')
    
    OPTIONAL {
        ?class rdfs:subClassOf ?parentClass .
        ?parentClass rdfs:label ?parentLabel .
        FILTER (LANG(?parentLabel) = 'zh' || LANG(?parentLabel) = 'en')
    }
    OPTIONAL {
        ?class rdfs:subClassOf ?bfoAlignment .
        FILTER (STRSTARTS(STR(?bfoAlignment), "http://purl.obolibrary.org/obo/bfo/2.0#"))
    }
}
ORDER BY ?classLabel
```

**用途**: 本体浏览、导航树构建  
**输出**: class, label, parentClass, parentLabel, bfoAlignment

---

## Q2: 对象属性域范围

```sparql
PREFIX hfsco: <http://huyanzhao.org/ontology/hfsco#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>

SELECT ?property ?propertyLabel ?domain ?domainLabel ?range ?rangeLabel ?inverseOf ?transitive
WHERE {
    ?property a owl:ObjectProperty .
    ?property rdfs:label ?propertyLabel .
    FILTER (LANG(?propertyLabel) = 'zh' || LANG(?propertyLabel) = 'en')
    
    OPTIONAL { ?property rdfs:domain ?domain . ?domain rdfs:label ?domainLabel . }
    OPTIONAL { ?property rdfs:range ?range . ?range rdfs:label ?rangeLabel . }
    OPTIONAL { ?property owl:inverseOf ?inverseOf . }
    OPTIONAL { ?property a owl:TransitiveProperty . BIND(true AS ?transitive) }
}
ORDER BY ?propertyLabel
```

**用途**: 属性检查、建模文档生成

---

## Q3: 数据属性类型约束

```sparql
PREFIX hfsco: <http://huyanzhao.org/ontology/hfsco#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>

SELECT ?property ?propertyLabel ?domain ?domainLabel ?range ?comment
WHERE {
    ?property a owl:DatatypeProperty .
    ?property rdfs:label ?propertyLabel .
    FILTER (LANG(?propertyLabel) = 'zh' || LANG(?propertyLabel) = 'en')
    
    OPTIONAL { ?property rdfs:domain ?domain . ?domain rdfs:label ?domainLabel . }
    OPTIONAL { ?property rdfs:range ?range . }
    OPTIONAL { ?property rdfs:comment ?comment . FILTER (LANG(?comment) = 'zh') }
}
ORDER BY ?propertyLabel
```

---

## Q4: 所有实例及关键属性

```sparql
PREFIX hfsco: <http://huyanzhao.org/ontology/hfsco#>
PREFIX hfsco-yj: <http://huyanzhao.org/ontology/hfsco/yijing#>
PREFIX hfsco-geo: <http://huyanzhao.org/ontology/hfsco/geography#>
PREFIX hfsco-eco: <http://huyanzhao.org/ontology/hfsco/ecology#>
PREFIX hfsco-act: <http://huyanzhao.org/ontology/hfsco/actuarial#>
PREFIX hfsco-ext: <http://huyanzhao.org/ontology/hfsco/extension#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>

SELECT ?instance ?instanceLabel ?types ?hasCoordinate ?hasElevation ?hasTimeRange ?hasAuspiciousnessLevel
WHERE {
    ?instance a owl:NamedIndividual .
    ?instance rdfs:label ?instanceLabel .
    FILTER (LANG(?instanceLabel) = 'zh' || LANG(?instanceLabel) = 'en')
    
    {
        SELECT ?instance (GROUP_CONCAT(DISTINCT ?typeLabel; SEPARATOR="; ") AS ?types)
        WHERE {
            ?instance a ?type .
            ?type rdfs:label ?typeLabel .
            FILTER (LANG(?typeLabel) = 'zh' || LANG(?typeLabel) = 'en')
        }
    }
    
    OPTIONAL { ?instance hfsco:hasCoordinate ?hasCoordinate . }
    OPTIONAL { ?instance hfsco:hasElevation ?hasElevation . }
    OPTIONAL { ?instance hfsco:hasTimeRange ?hasTimeRange . }
    OPTIONAL { ?instance hfsco:hasAuspiciousnessLevel ?hasAuspiciousnessLevel . }
}
ORDER BY ?instanceLabel
```

---

## Q5: 命名空间实体统计

```sparql
PREFIX hfsco: <http://huyanzhao.org/ontology/hfsco#>
PREFIX hfsco-yj: <http://huyanzhao.org/ontology/hfsco/yijing#>
PREFIX hfsco-geo: <http://huyanzhao.org/ontology/hfsco/geography#>
PREFIX hfsco-eco: <http://huyanzhao.org/ontology/hfsco/ecology#>
PREFIX hfsco-act: <http://huyanzhao.org/ontology/hfsco/actuarial#>
PREFIX hfsco-ext: <http://huyanzhao.org/ontology/hfsco/extension#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>

SELECT ?namespace (COUNT(DISTINCT ?entity) AS ?count)
WHERE {
    ?entity a owl:NamedIndividual .
    BIND(REPLACE(STR(?entity), "^(.*[#/])[^#/]+$", "$1") AS ?namespace)
}
GROUP BY ?namespace
ORDER BY DESC(?count)
```

---

## Q6: 必需标注完整性验证

```sparql
PREFIX hfsco: <http://huyanzhao.org/ontology/hfsco#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX dcterms: <http://purl.org/dc/terms/>
PREFIX prov: <http://www.w3.org/ns/prov#>

SELECT ?entity ?entityLabel ?hasLabel ?hasComment ?hasSource ?hasGeneratedBy
WHERE {
    ?entity a ?type .
    FILTER (?type IN (owl:Class, owl:ObjectProperty, owl:DatatypeProperty))
    ?entity rdfs:label ?entityLabel .
    
    BIND(EXISTS { ?entity rdfs:label ?l . FILTER (LANG(?l) = 'zh' && EXISTS { ?entity rdfs:label ?l2 . FILTER (LANG(?l2) = 'en') }) } AS ?hasLabel)
    BIND(EXISTS { ?entity rdfs:comment ?c . FILTER (LANG(?c) = 'zh') } AS ?hasComment)
    BIND(EXISTS { ?entity dcterms:source ?s } AS ?hasSource)
    BIND(EXISTS { ?entity prov:wasGeneratedBy ?g } AS ?hasGeneratedBy)
    
    FILTER (!?hasLabel || !?hasComment || !?hasSource || !?hasGeneratedBy)
}
ORDER BY ?entityLabel
```

---

## Q7: 案例研究索引

```sparql
PREFIX hfsco-ext: <http://huyanzhao.org/ontology/hfsco/extension#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?case ?caseLabel ?caseId ?caseType ?location ?coreTheory ?dataIndicator ?outcome ?status
WHERE {
    ?case a hfsco-ext:CaseStudy .
    ?case rdfs:label ?caseLabel .
    OPTIONAL { ?case hfsco-ext:caseId ?caseId . }
    OPTIONAL { ?case hfsco-ext:caseType ?caseType . }
    OPTIONAL { ?case hfsco-ext:location ?location . }
    OPTIONAL { ?case hfsco-ext:coreTheory ?coreTheory . }
    OPTIONAL { ?case hfsco-ext:dataIndicator ?dataIndicator . }
    OPTIONAL { ?case hfsco-ext:outcome ?outcome . }
    OPTIONAL { ?case hfsco-ext:status ?status . }
}
ORDER BY ?caseId
```

---

## Q8: 数据资产清单

```sparql
PREFIX hfsco-ext: <http://huyanzhao.org/ontology/hfsco/extension#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?asset ?assetLabel ?assetId ?category ?format ?scale ?accessLevel ?status
WHERE {
    ?asset a hfsco-ext:DataAsset .
    ?asset rdfs:label ?assetLabel .
    OPTIONAL { ?asset hfsco-ext:assetId ?assetId . }
    OPTIONAL { ?asset hfsco-ext:category ?category . }
    OPTIONAL { ?asset hfsco-ext:format ?format . }
    OPTIONAL { ?asset hfsco-ext:scale ?scale . }
    OPTIONAL { ?asset hfsco-ext:accessLevel ?accessLevel . }
    OPTIONAL { ?asset hfsco-ext:status ?status . }
}
ORDER BY ?assetId
```