# 跨领域综合查询 查询模板

> 文件: `cross_domain/cross_domain_queries.sparql`
> 说明: 案例全景/穴场关联/古村落/精算应用/元运关联/数据血缘/风水质量传播/合规检查/统计摘要/健康检查
> 查询数: 10

---

## 查询列表

### Q1: 案例全景视图 [参数: inputCaseId]

**描述**: 给定案例 ID 查询其理论、地理、生态、精算、数据资产全关联

**参数**: inputCaseId

**查询预览**:
```sparql
...
```

**运行命令**:
```bash
python sparql/run_query.py --query cross_domain:Q1 --format csv --output cross_domain_q1.csv
```

---

### Q2: 穴场-地理-生态-吉凶关联

**描述**: 穴场及其附近山川/河流/聚落/风水林/坐标/明堂水口朝案

**参数**: 无

**查询预览**:
```sparql
# 查询穴场及其地理环境、生态特征、吉凶等级的综合关联...
```

**运行命令**:
```bash
python sparql/run_query.py --query cross_domain:Q2 --format csv --output cross_domain_q2.csv
```

---

### Q3: 古村落保护综合视图

**描述**: 聚落人口/宗族/风水林/祠堂/非遗/文旅产业/案例理论/数据指标

**参数**: 无

**查询预览**:
```sparql
SELECT ?settlement ?settLabel ?population ?surname ?clan ?fengshuiForest ?ancestralHall
       ?ich ?industry ?revenue ?tourismGrowth ?caseLabel ?coreTheory
WHERE {
    ?settlement a hfsco-eco:Settlement .
    ?settlement rdfs:label ?settLabel .
    ?settlement hfsco-eco:hasPopulation ?population .
    ?settlement hfsco-eco:hasSurname ?surname .
    OPTIONAL { ?settlement hfsco-eco:hasClan ?clan . }
    OPTIONAL { ?settlement hfsco-eco:hasFengShuiForest ?fengshuiForest . }
    OPTIONAL { ?settle...
```

**运行命令**:
```bash
python sparql/run_query.py --query cross_domain:Q3 --format csv --output cross_domain_q3.csv
```

---

### Q4: 精算模型在风水规划中的应用

**描述**: 生存模型 C-index/Level 1A 及其在选址决策案例中的应用

**参数**: 无

**查询预览**:
```sparql
SELECT ?model ?modelLabel ?cohort ?cIndex ?level1A ?algorithm
       ?appliedCase ?caseLabel ?location ?outcome
WHERE {
    ?model a hfsco-act:SurvivalModel .
    ?model rdfs:label ?modelLabel .
    ?model hfsco-act:hasCIndex ?cIndex .
    ?model hfsco-act:hasLevel1A ?level1A .
    ?model hfsco-act:hasAlgorithm ?algorithm .
    OPTIONAL { ?model hfsco-act:hasCohort ?cohort . }

    # 应用案例
    OPTIONAL {
        ?case a hfsco-ext:CaseStudy .
        ?case hfsco-ext:usesActuarialModel ?model ....
```

**运行命令**:
```bash
python sparql/run_query.py --query cross_domain:Q4 --format csv --output cross_domain_q4.csv
```

---

### Q5: 元运周期与环境变化关联

**描述**: 各元运的气候/地质/聚落/人口代理指标

**参数**: 无

**查询预览**:
```sparql
# 查询各元运期间的气候/地理/生态/人文变化...
```

**运行命令**:
```bash
python sparql/run_query.py --query cross_domain:Q5 --format csv --output cross_domain_q5.csv
```

---

### Q6: 数据资产血缘追踪

**描述**: 从原始数据到模型到案例的全链路追踪

**参数**: 无

**查询预览**:
```sparql
SELECT ?asset ?assetLabel ?category ?format ?scale ?accessLevel ?status
       ?derivedModels ?usedInCases
WHERE {
    ?asset a hfsco-ext:DataAsset .
    ?asset rdfs:label ?assetLabel .
    OPTIONAL { ?asset hfsco-ext:category ?category . }
    OPTIONAL { ?asset hfsco-ext:format ?format . }
    OPTIONAL { ?asset hfsco-ext:scale ?scale . }
    OPTIONAL { ?asset hfsco-ext:accessLevel ?accessLevel . }
    OPTIONAL { ?asset hfsco-ext:status ?status . }

    # 派生模型
    OPTIONAL {
        SELECT ?...
```

**运行命令**:
```bash
python sparql/run_query.py --query cross_domain:Q6 --format csv --output cross_domain_q6.csv
```

---

### Q7: 风水质量传播路径

**描述**: 龙脉→穴场→聚落→产业→人口健康的完整因果链

**参数**: 无

**查询预览**:
```sparql
SELECT ?dragonVein ?dvLabel ?xueChang ?xcLabel ?auspiciousnessLevel
       ?settlement ?sLabel ?population ?industry ?revenue
       ?cohort ?cLabel ?lifeExpectancy ?mortalityRate
WHERE {
    ?dragonVein a hfsco-geo:Mountain .  # 简化：山脉作为龙脉
    ?dragonVein rdfs:label ?dvLabel .

    ?xueChang a hfsco-yj:XueChang .
    ?xueChang rdfs:label ?xcLabel .
    ?xueChang hfsco-yj:hasAuspiciousnessLevel ?auspiciousnessLevel .
    ?xueChang hfsco-yj:faces ?shan .
    ?shan hfsco-yj:mountain ?dvMountain...
```

**运行命令**:
```bash
python sparql/run_query.py --query cross_domain:Q7 --format csv --output cross_domain_q7.csv
```

---

### Q8: 标准合规检查

**描述**: 案例/模型/数据/生存模型对适用标准的合规状态与缺口

**参数**: 无

**查询预览**:
```sparql
SELECT ?entity ?entityLabel ?type ?applicableStandards ?complianceStatus ?gaps
WHERE {
    ?entity a ?type .
    FILTER (?type IN (hfsco-ext:CaseStudy, hfsco-act:ActuarialModel, hfsco-ext:DataAsset, hfsco-act:SurvivalModel))
    ?entity rdfs:label ?entityLabel .

    # 适用标准
    OPTIONAL {
        SELECT ?entity (GROUP_CONCAT(DISTINCT ?stdLabel; SEPARATOR="; ") AS ?applicableStandards)
        WHERE {
            ?std a hfsco-ext:Standard .
            ?std rdfs:label ?stdLabel .
            ...
```

**运行命令**:
```bash
python sparql/run_query.py --query cross_domain:Q8 --format csv --output cross_domain_q8.csv
```

---

### Q9: 知识图谱统计摘要

**描述**: 类/属性/实例/案例/资产/穴场/聚落/模型计数

**参数**: 无

**查询预览**:
```sparql
SELECT (COUNT(DISTINCT ?class) AS ?classCount)
       (COUNT(DISTINCT ?objProp) AS ?objPropCount)
       (COUNT(DISTINCT ?dtProp) AS ?dtPropCount)
       (COUNT(DISTINCT ?instance) AS ?instanceCount)
       (COUNT(DISTINCT ?case) AS ?caseCount)
       (COUNT(DISTINCT ?asset) AS ?assetCount)
WHERE {
    OPTIONAL { ?class a owl:Class . }
    OPTIONAL { ?objProp a owl:ObjectProperty . }
    OPTIONAL { ?dtProp a owl:DatatypeProperty . }
    OPTIONAL { ?instance a owl:NamedIndividual . }
    OPTIONAL...
```

**运行命令**:
```bash
python sparql/run_query.py --query cross_domain:Q9 --format csv --output cross_domain_q9.csv
```

---

### Q10: SPARQL 端点健康检查

**描述**: 本体/实例/案例/资产/穴场/聚落/模型加载情况自检

**参数**: 无

**查询预览**:
```sparql
SELECT ?test ?result
WHERE {
    {
        SELECT "本体加载" AS ?test (COUNT(*) AS ?result)
        WHERE { ?s a owl:Class . }
    } UNION {
        SELECT "实例加载" AS ?test (COUNT(*) AS ?result)
        WHERE { ?s a owl:NamedIndividual . }
    } UNION {
        SELECT "案例数量" AS ?test (COUNT(*) AS ?result)
        WHERE { ?s a hfsco-ext:CaseStudy . }
    } UNION {
        SELECT "数据资产" AS ?test (COUNT(*) AS ?result)
        WHERE { ?s a hfsco-ext:DataAsset . }
    } UNION {
        SELECT "穴场数量" AS ?t...
```

**运行命令**:
```bash
python sparql/run_query.py --query cross_domain:Q10 --format csv --output cross_domain_q10.csv
```

---



## 运行所有查询

```bash
# 运行该领域所有查询并导出 CSV
for q in [{'id': 'Q1', 'name': '案例全景视图', 'params': ['inputCaseId'], 'description': '给定案例 ID 查询其理论、地理、生态、精算、数据资产全关联'}, {'id': 'Q2', 'name': '穴场-地理-生态-吉凶关联', 'description': '穴场及其附近山川/河流/聚落/风水林/坐标/明堂水口朝案'}, {'id': 'Q3', 'name': '古村落保护综合视图', 'description': '聚落人口/宗族/风水林/祠堂/非遗/文旅产业/案例理论/数据指标'}, {'id': 'Q4', 'name': '精算模型在风水规划中的应用', 'description': '生存模型 C-index/Level 1A 及其在选址决策案例中的应用'}, {'id': 'Q5', 'name': '元运周期与环境变化关联', 'description': '各元运的气候/地质/聚落/人口代理指标'}, {'id': 'Q6', 'name': '数据资产血缘追踪', 'description': '从原始数据到模型到案例的全链路追踪'}, {'id': 'Q7', 'name': '风水质量传播路径', 'description': '龙脉→穴场→聚落→产业→人口健康的完整因果链'}, {'id': 'Q8', 'name': '标准合规检查', 'description': '案例/模型/数据/生存模型对适用标准的合规状态与缺口'}, {'id': 'Q9', 'name': '知识图谱统计摘要', 'description': '类/属性/实例/案例/资产/穴场/聚落/模型计数'}, {'id': 'Q10', 'name': 'SPARQL 端点健康检查', 'description': '本体/实例/案例/资产/穴场/聚落/模型加载情况自检'}]; do
  qid=$(echo $q | cut -d: -f2)
  python sparql/run_query.py --query cross_domain:$qid --format csv --output cross_domain_$qid.csv
done
```

## 参考

- [查询库概览](overview.md)
- [交互查询台](console.md)

查询元数据源文件：`sparql/query_catalog.json`。
