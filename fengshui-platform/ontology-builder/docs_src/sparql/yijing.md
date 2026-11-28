# SPARQL 易学时空查询

> 文件: `sparql/yijing/yijing_queries.sparql`  
> 查询数: 10

---

## Q1: 九元运完整信息

```sparql
PREFIX hfsco: <http://huyanzhao.org/ontology/hfsco#>
PREFIX hfsco-yj: <http://huyanzhao.org/ontology/hfsco/yijing#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?yuanYun ?label ?timeRange ?guaQi ?guaQiLabel ?direction
WHERE {
    ?yuanYun a hfsco-yj:YuanYun .
    ?yuanYun rdfs:label ?label .
    FILTER (LANG(?label) = 'zh' || LANG(?label) = 'en')
    OPTIONAL { ?yuanYun hfsco:hasTimeRange ?timeRange . }
    OPTIONAL { 
        ?yuanYun hfsco-yj:hasGuaQi ?guaQi .
        ?guaQi rdfs:label ?guaQiLabel .
        ?guaQi hfsco-yj:associatedDirection ?direction .
    }
}
ORDER BY ?timeRange
```

**用途**: 获取九个元运的时间范围、当令卦气、旺方向

---

## Q2: 指定元运的卦气状态

```sparql
PREFIX hfsco-yj: <http://huyanzhao.org/ontology/hfsco/yijing#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?guaQi ?label ?direction ?season ?state ?stateLabel
WHERE {
    VALUES ?inputYuanYun { hfsco-yj:yuan-yun-8 }  # 可替换
    
    ?guaQi a hfsco-yj:GuaQi .
    ?guaQi rdfs:label ?label .
    FILTER (LANG(?label) = 'zh' || LANG(?label) = 'en')
    OPTIONAL { ?guaQi hfsco-yj:associatedDirection ?direction . }
    OPTIONAL { ?guaQi hfsco-yj:associatedSeason ?season . }
    OPTIONAL { 
        ?guaQi hfsco-yj:associatedYuanYun ?inputYuanYun .
        ?guaQi hfsco-yj:hasState ?state .
        ?state rdfs:label ?stateLabel .
        FILTER (LANG(?stateLabel) = 'zh' || LANG(?stateLabel) = 'en')
    }
}
```

**参数**: `inputYuanYun` (如 `hfsco-yj:yuan-yun-8`)  
**用途**: 给定元运查询其卦气、方位、季节、旺相休囚死状态

---

## Q3: 六十甲子完整表

```sparql
PREFIX hfsco-yj: <http://huyanzhao.org/ontology/hfsco/yijing#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?naJia ?label ?heavenlyStem ?earthlyBranch ?naYin ?element
WHERE {
    ?naJia a hfsco-yj:NaJia .
    ?naJia rdfs:label ?label .
    FILTER (LANG(?label) = 'zh' || LANG(?label) = 'en')
    ?naJia hfsco-yj:heavenlyStem ?heavenlyStem .
    ?naJia hfsco-yj:earthlyBranch ?earthlyBranch .
    ?naJia hfsco-yj:naYin ?naYin .
    ?naJia hfsco-yj:element ?element .
}
ORDER BY ?naJia
```

---

## Q4: 八卦象义

```sparql
PREFIX hfsco-yj: <http://huyanzhao.org/ontology/hfsco/yijing#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?baGua ?label ?trigram ?element ?direction ?family ?binaryCode
WHERE {
    ?baGua a hfsco-yj:BaGua .
    ?baGua rdfs:label ?label .
    FILTER (LANG(?label) = 'zh' || LANG(?label) = 'en')
    OPTIONAL { ?baGua hfsco-yj:trigram ?trigram . }
    OPTIONAL { ?baGua hfsco-yj:element ?element . }
    OPTIONAL { ?baGua hfsco-yj:direction ?direction . }
    OPTIONAL { ?baGua hfsco-yj:family ?family . }
    OPTIONAL { ?baGua hfsco-yj:binaryCode ?binaryCode . }
}
ORDER BY ?baGua
```

---

## Q5: 五行生克关系图谱

```sparql
PREFIX hfsco-yj: <http://huyanzhao.org/ontology/hfsco/yijing#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?source ?sourceLabel ?relation ?target ?targetLabel
WHERE {
    {
        ?source a hfsco-yj:WuXing .
        ?source rdfs:label ?sourceLabel .
        FILTER (LANG(?sourceLabel) = 'zh')
        ?source hfsco-yj:generates ?target .
        ?target rdfs:label ?targetLabel .
        FILTER (LANG(?targetLabel) = 'zh')
        BIND("生" AS ?relation)
    } UNION {
        ?source a hfsco-yj:WuXing .
        ?source rdfs:label ?sourceLabel .
        FILTER (LANG(?sourceLabel) = 'zh')
        ?source hfsco-yj:overcomes ?target .
        ?target rdfs:label ?targetLabel .
        FILTER (LANG(?targetLabel) = 'zh')
        BIND("克" AS ?relation)
    }
}
ORDER BY ?sourceLabel ?relation
```

---

## Q6: 穴场吉凶等级及坐向

```sparql
PREFIX hfsco: <http://huyanzhao.org/ontology/hfsco#>
PREFIX hfsco-yj: <http://huyanzhao.org/ontology/hfsco/yijing#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?xueChang ?label ?level ?mountain ?facing ?period ?coordinate ?elevation ?mingTang ?shuiKou ?chaoAn
WHERE {
    ?xueChang a hfsco-yj:XueChang .
    ?xueChang rdfs:label ?label .
    FILTER (LANG(?label) = 'zh' || LANG(?label) = 'en')
    ?xueChang hfsco-yj:hasAuspiciousnessLevel ?level .
    OPTIONAL { ?xueChang hfsco-yj:faces ?shan .
        ?shan hfsco-yj:mountain ?mountain .
        ?shan hfsco-yj:facing ?facing .
        ?shan hfsco-yj:period ?period .
    }
    OPTIONAL { ?xueChang hfsco:hasCoordinate ?coordinate . }
    OPTIONAL { ?xueChang hfsco:hasElevation ?elevation . }
    OPTIONAL { ?xueChang hfsco-yj:hasMingTang ?mingTang . }
    OPTIONAL { ?xueChang hfsco-yj:hasShuiKou ?shuiKou . }
    OPTIONAL { ?xueChang hfsco-yj:hasChaoAn ?chaoAn . }
}
ORDER BY ?level ?label
```

---

## Q7: 二十四山元运吉凶

```sparql
PREFIX hfsco-yj: <http://huyanzhao.org/ontology/hfsco/yijing#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?shan ?label ?mountain ?facing ?period ?auspiciousness ?guaQi ?element
WHERE {
    ?shan a hfsco-yj:ErShiSiShan .
    ?shan rdfs:label ?label .
    FILTER (LANG(?label) = 'zh' || LANG(?label) = 'en')
    ?shan hfsco-yj:mountain ?mountain .
    ?shan hfsco-yj:facing ?facing .
    ?shan hfsco-yj:period ?period .
    OPTIONAL { 
        ?shan hfsco-yj:hasAuspiciousness ?auspiciousness .
        ?auspiciousness rdfs:label ?auspiciousLabel .
    }
    OPTIONAL { ?shan hfsco-yj:associatedGuaQi ?guaQi .
        ?guaQi hfsco-yj:element ?element .
    }
}
ORDER BY ?period ?mountain
```

---

## Q8: 空间邻近查询示例

```sparql
PREFIX hfsco: <http://huyanzhao.org/ontology/hfsco#>
PREFIX hfsco-yj: <http://huyanzhao.org/ontology/hfsco/yijing#>
PREFIX hfsco-geo: <http://huyanzhao.org/ontology/hfsco/geography#>
PREFIX hfsco-eco: <http://huyanzhao.org/ontology/hfsco/ecology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?entity ?label ?type ?coordinate ?distance
WHERE {
    ?entity a ?type .
    FILTER (?type IN (hfsco-yj:XueChang, hfsco-geo:Mountain, hfsco-geo:River, hfsco-eco:Settlement))
    ?entity rdfs:label ?label .
    ?entity hfsco:hasCoordinate ?coordinate .
    # 示例: 安徽绩溪地区 (经度 117.5-119.0, 纬度 29.0-30.5)
    FILTER (REGEX(?coordinate, "^11[789]\\.") && REGEX(?coordinate, ",2[90]\\."))
    BIND("近似匹配" AS ?distance)
}
ORDER BY ?type ?label
LIMIT 50
```

---

## Q9: 吉凶等级层级及实例

```sparql
PREFIX hfsco-yj: <http://huyanzhao.org/ontology/hfsco/yijing#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?level ?levelLabel ?levelOrder ?instances
WHERE {
    ?level a hfsco-yj:AuspiciousnessLevel .
    ?level rdfs:label ?levelLabel .
    FILTER (LANG(?levelLabel) = 'zh' || LANG(?levelLabel) = 'en')
    OPTIONAL { ?level hfsco-yj:levelOrder ?levelOrder . }
    
    {
        SELECT ?level (GROUP_CONCAT(DISTINCT ?instLabel; SEPARATOR="; ") AS ?instances)
        WHERE {
            ?instance hfsco-yj:hasAuspiciousnessLevel ?levelLabel .
            ?instance rdfs:label ?instLabel .
        }
        GROUP BY ?level
    }
}
ORDER BY ?levelOrder
```

---

## Q10: 河图洛书/九宫/紫白/玄空/三元九运

```sparql
PREFIX hfsco-yj: <http://huyanzhao.org/ontology/hfsco/yijing#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?concept ?label ?type ?associatedGuaQi ?associatedBaGua ?number ?description
WHERE {
    ?concept a ?type .
    FILTER (?type IN (hfsco-yj:HeTuLuoShu, hfsco-yj:JiuGong, hfsco-yj:ZiBaiFeiXing, hfsco-yj:XuanKongFeiXing, hfsco-yj:SanYuanJiuYun))
    ?concept rdfs:label ?label .
    FILTER (LANG(?label) = 'zh' || LANG(?label) = 'en')
    OPTIONAL { ?concept hfsco-yj:associatedGuaQi ?associatedGuaQi . }
    OPTIONAL { ?concept hfsco-yj:associatedBaGua ?associatedBaGua . }
    OPTIONAL { ?concept hfsco-yj:number ?number . }
    OPTIONAL { ?concept rdfs:comment ?description . FILTER (LANG(?description) = 'zh') }
}
ORDER BY ?type ?number ?label
```