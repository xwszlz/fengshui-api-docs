# SPARQL 地理环境查询

> 文件: `sparql/geography/geography_queries.sparql`  
> 查询数: 12

---

## Q1: 地形单元层级

```sparql
PREFIX hfsco-geo: <http://huyanzhao.org/ontology/hfsco/geography#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?landform ?label ?parent ?parentLabel ?elevation ?geology ?vegetation
WHERE {
    ?landform a hfsco-geo:Landform .
    ?landform rdfs:label ?label .
    FILTER (LANG(?label) = 'zh' || LANG(?label) = 'en')
    OPTIONAL { 
        ?landform rdfs:subClassOf ?parent .
        ?parent rdfs:label ?parentLabel .
        FILTER (?parent != geosparql:Feature)
    }
    OPTIONAL { ?landform hfsco:hasElevation ?elevation . }
    OPTIONAL { ?landform hfsco-geo:hasGeology ?geology . }
    OPTIONAL { ?landform hfsco-geo:hasVegetation ?vegetation . }
}
ORDER BY ?parentLabel ?label
```

---

## Q2: 山体详细信息

```sparql
PREFIX hfsco-geo: <http://huyanzhao.org/ontology/hfsco/geography#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?mountain ?label ?elevation ?coordinate ?geology ?vegetation ?famous
WHERE {
    ?mountain a hfsco-geo:Mountain .
    ?mountain rdfs:label ?label .
    FILTER (LANG(?label) = 'zh' || LANG(?label) = 'en')
    OPTIONAL { ?mountain hfsco:hasElevation ?elevation . }
    OPTIONAL { ?mountain hfsco:hasCoordinate ?coordinate . }
    OPTIONAL { ?mountain hfsco-geo:hasGeology ?geology . }
    OPTIONAL { ?mountain hfsco-geo:hasVegetation ?vegetation . }
    OPTIONAL { ?mountain hfsco-geo:isFamous ?famous . }
}
ORDER BY DESC(?elevation)
```

---

## Q3: 河流系统

```sparql
PREFIX hfsco-geo: <http://huyanzhao.org/ontology/hfsco/geography#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?river ?label ?length ?drainageArea ?source ?mouth ?flowsInto ?waterQuality
WHERE {
    ?river a hfsco-geo:River .
    ?river rdfs:label ?label .
    FILTER (LANG(?label) = 'zh' || LANG(?label) = 'en')
    OPTIONAL { ?river hfsco-geo:hasLength ?length . }
    OPTIONAL { ?river hfsco-geo:hasDrainageArea ?drainageArea . }
    OPTIONAL { ?river hfsco-geo:hasSource ?source . }
    OPTIONAL { ?river hfsco-geo:hasMouth ?mouth . }
    OPTIONAL { ?river hfsco-geo:flowsInto ?flowsInto . }
    OPTIONAL { ?river hfsco-geo:hasWaterQuality ?waterQuality . }
}
ORDER BY DESC(?length)
```

---

## Q4: 水文网络拓扑 (property path)

```sparql
PREFIX hfsco-geo: <http://huyanzhao.org/ontology/hfsco/geography#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?upstream ?upLabel ?downstream ?downLabel
WHERE {
    ?upstream a hfsco-geo:HydrologyFeature .
    ?upstream rdfs:label ?upLabel .
    FILTER (LANG(?upLabel) = 'zh')
    ?upstream hfsco-geo:flowsInto+ ?downstream .
    ?downstream rdfs:label ?downLabel .
    FILTER (LANG(?downLabel) = 'zh')
}
ORDER BY ?upLabel
```

---

## Q5: 湖泊/水库信息

```sparql
PREFIX hfsco-geo: <http://huyanzhao.org/ontology/hfsco/geography#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?lake ?label ?area ?coordinate ?waterQuality ?inFlow ?outFlow ?basin
WHERE {
    ?lake a hfsco-geo:Lake .
    ?lake rdfs:label ?label .
    FILTER (LANG(?label) = 'zh' || LANG(?label) = 'en')
    OPTIONAL { ?lake hfsco-geo:hasArea ?area . }
    OPTIONAL { ?lake hfsco:hasCoordinate ?coordinate . }
    OPTIONAL { ?lake hfsco-geo:hasWaterQuality ?waterQuality . }
    OPTIONAL { ?lake hfsco-geo:hasInFlow ?inFlow . }
    OPTIONAL { ?lake hfsco-geo:hasOutFlow ?outFlow . }
    OPTIONAL { ?lake hfsco-geo:belongsToBasin ?basin . }
}
ORDER BY DESC(?area)
```

---

## Q6: 关口/垭口

```sparql
PREFIX hfsco-geo: <http://huyanzhao.org/ontology/hfsco/geography#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?pass ?label ?elevation ?coordinate ?connectsRegion1 ?connectsRegion2 ?strategic
WHERE {
    ?pass a hfsco-geo:Pass .
    ?pass rdfs:label ?label .
    FILTER (LANG(?label) = 'zh' || LANG(?label) = 'en')
    OPTIONAL { ?pass hfsco:hasElevation ?elevation . }
    OPTIONAL { ?pass hfsco:hasCoordinate ?coordinate . }
    OPTIONAL { ?pass hfsco-geo:connectsRegion ?connectsRegion1 . }
    OPTIONAL { ?pass hfsco-geo:connectsRegion ?connectsRegion2 . }
    OPTIONAL { ?pass hfsco-geo:hasStrategicValue ?strategic . }
}
ORDER BY ?elevation
```

---

## Q7: 盆地/平原/农业区划

```sparql
PREFIX hfsco-geo: <http://huyanzhao.org/ontology/hfsco/geography#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?region ?label ?type ?area ?coordinate ?cropSystem ?mainCrops ?population
WHERE {
    ?region a ?type .
    FILTER (?type IN (hfsco-geo:Basin, hfsco-geo:Plain, hfsco-geo:AgriculturalRegion))
    ?region rdfs:label ?label .
    FILTER (LANG(?label) = 'zh' || LANG(?label) = 'en')
    OPTIONAL { ?region hfsco-geo:hasArea ?area . }
    OPTIONAL { ?region hfsco:hasCoordinate ?coordinate . }
    OPTIONAL { ?region hfsco-geo:hasCropSystem ?cropSystem . }
    OPTIONAL { ?region hfsco-geo:hasMainCrops ?mainCrops . }
    OPTIONAL { ?region hfsco-geo:hasPopulation ?population . }
}
ORDER BY ?type ?label
```

---

## Q8: 地质断层/构造带

```sparql
PREFIX hfsco-geo: <http://huyanzhao.org/ontology/hfsco/geography#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?fault ?label ?length ?strike ?dip ?activity ?seismicRisk ?majorQuakes
WHERE {
    ?fault a hfsco-geo:Fault .
    ?fault rdfs:label ?label .
    FILTER (LANG(?label) = 'zh' || LANG(?label) = 'en')
    OPTIONAL { ?fault hfsco-geo:hasLength ?length . }
    OPTIONAL { ?fault hfsco-geo:hasStrike ?strike . }
    OPTIONAL { ?fault hfsco-geo:hasDip ?dip . }
    OPTIONAL { ?fault hfsco-geo:hasActivity ?activity . }
    OPTIONAL { ?fault hfsco-geo:hasSeismicRisk ?seismicRisk . }
    OPTIONAL { ?fault hfsco-geo:hasMajorQuakes ?majorQuakes . }
}
ORDER BY ?label
```

---

## Q9: 特殊地貌 (喀斯特/丹霞/冰川/沙漠)

```sparql
PREFIX hfsco-geo: <http://huyanzhao.org/ontology/hfsco/geography#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?feature ?label ?type ?coordinate ?area ?rockType ?protectionLevel ?unesco
WHERE {
    ?feature a ?type .
    FILTER (?type IN (hfsco-geo:Karst, hfsco-geo:Danxia, hfsco-geo:Glacier, hfsco-geo:Desert))
    ?feature rdfs:label ?label .
    FILTER (LANG(?label) = 'zh' || LANG(?label) = 'en')
    OPTIONAL { ?feature hfsco:hasCoordinate ?coordinate . }
    OPTIONAL { ?feature hfsco-geo:hasArea ?area . }
    OPTIONAL { ?feature hfsco-geo:hasRockType ?rockType . }
    OPTIONAL { ?feature hfsco-geo:hasProtectionLevel ?protectionLevel . }
    OPTIONAL { ?feature hfsco-geo:isUNESCO ?unesco . }
}
ORDER BY ?type ?label
```

---

## Q10: 地热/矿产资源

```sparql
PREFIX hfsco-geo: <http://huyanzhao.org/ontology/hfsco/geography#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?resource ?label ?type ?coordinate ?capacity ?temperature ?reserve ?resourceType ?status ?value
WHERE {
    ?resource a ?type .
    FILTER (?type IN (hfsco-geo:Geothermal, hfsco-geo:MineralDeposit))
    ?resource rdfs:label ?label .
    FILTER (LANG(?label) = 'zh' || LANG(?label) = 'en')
    OPTIONAL { ?resource hfsco:hasCoordinate ?coordinate . }
    OPTIONAL { ?resource hfsco-geo:hasCapacity ?capacity . }
    OPTIONAL { ?resource hfsco-geo:hasTemperature ?temperature . }
    OPTIONAL { ?resource hfsco-geo:hasReserve ?reserve . }
    OPTIONAL { ?resource hfsco-geo:hasResourceType ?resourceType . }
    OPTIONAL { ?resource hfsco-geo:hasStatus ?status . }
    OPTIONAL { ?resource hfsco-geo:hasEconomicValue ?value . }
}
ORDER BY ?type ?label
```

---

## Q11: 空间范围查询

```sparql
PREFIX hfsco: <http://huyanzhao.org/ontology/hfsco#>
PREFIX hfsco-geo: <http://huyanzhao.org/ontology/hfsco/geography#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?feature ?label ?type ?coordinate
WHERE {
    ?feature a hfsco-geo:Landform .
    ?feature rdfs:label ?label .
    ?feature hfsco:hasCoordinate ?coordinate .
    # 示例: 安徽绩溪地区 (经度 117.5-119.0, 纬度 29.0-30.5)
    FILTER (REGEX(?coordinate, "^11[789]\\.") && REGEX(?coordinate, ",2[90]\\."))
}
LIMIT 50
```

**参数**: 经度范围 [minLon, maxLon], 纬度范围 [minLat, maxLat]

---

## Q12: 人文景观/聚落/建筑/塔楼

```sparql
PREFIX hfsco-geo: <http://huyanzhao.org/ontology/hfsco/geography#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?site ?label ?type ?coordinate ?elevation ?architectureStyle ?protectionLevel ?unesco
WHERE {
    ?site a ?type .
    FILTER (?type IN (hfsco-geo:HumanLandscape, hfsco-geo:Village, hfsco-geo:Building, hfsco-geo:Tower))
    ?site rdfs:label ?label .
    FILTER (LANG(?label) = 'zh' || LANG(?label) = 'en')
    OPTIONAL { ?site hfsco:hasCoordinate ?coordinate . }
    OPTIONAL { ?site hfsco:hasElevation ?elevation . }
    OPTIONAL { ?site hfsco-geo:hasArchitectureStyle ?architectureStyle . }
    OPTIONAL { ?site hfsco-geo:hasProtectionLevel ?protectionLevel . }
    OPTIONAL { ?site hfsco-geo:isUNESCO ?unesco . }
}
ORDER BY ?type ?label
```