# 人文生态领域查询 查询模板

> 文件: `ecology/ecology_queries.sparql`
> 说明: 聚落、宗族、姓氏、家谱、口述史、风水林、祠堂、非遗、集体记忆、治理、生态系统服务、产业模式、心理建构
> 查询数: 13

---

## 查询列表

### Q1: 聚落人口姓氏风水林

**描述**: 人口、姓氏、宗祠、风水林、坐标、海拔，按人口降序

**参数**: 无

**查询预览**:
```sparql
...
```

**运行命令**:
```bash
python sparql/run_query.py --query ecology:Q1 --format csv --output ecology_q1.csv
```

---

### Q2: 宗族谱系

**描述**: 始祖、世系、族谱、族规、祠堂、所属聚落

**参数**: 无

**查询预览**:
```sparql
# 查询穴场及其地理环境、生态特征、吉凶等级的综合关联...
```

**运行命令**:
```bash
python sparql/run_query.py --query ecology:Q2 --format csv --output ecology_q2.csv
```

---

### Q3: 姓氏分布人口

**描述**: 起源、人口、分布、主要聚居地，按人口降序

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
python sparql/run_query.py --query ecology:Q3 --format csv --output ecology_q3.csv
```

---

### Q4: 家谱详情

**描述**: 卷数、修次、收录人数、数字化状态、格式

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
python sparql/run_query.py --query ecology:Q4 --format csv --output ecology_q4.csv
```

---

### Q5: 口述史

**描述**: 受访者数、时长、语言、主题、数字化、转写状态

**参数**: 无

**查询预览**:
```sparql
# 查询各元运期间的气候/地理/生态/人文变化...
```

**运行命令**:
```bash
python sparql/run_query.py --query ecology:Q5 --format csv --output ecology_q5.csv
```

---

### Q6: 风水林生态服务

**描述**: 面积、树种、保护等级、调节微气候、庇护聚落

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
python sparql/run_query.py --query ecology:Q6 --format csv --output ecology_q6.csv
```

---

### Q7: 祠堂建筑艺术

**描述**: 面积、建筑风格、三雕、数字化、保护等级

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
python sparql/run_query.py --query ecology:Q7 --format csv --output ecology_q7.csv
```

---

### Q8: 非遗项目保护

**描述**: 级别、传承人、地点、濒危程度、保护措施、代表作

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
python sparql/run_query.py --query ecology:Q8 --format csv --output ecology_q8.csv
```

---

### Q9: 集体记忆载体

**描述**: 载体类型、内容主题、传承方式、社群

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
python sparql/run_query.py --query ecology:Q9 --format csv --output ecology_q9.csv
```

---

### Q10: 治理模式

**描述**: 自治章程、宗族调解、合作社、财务公开、事务公开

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
python sparql/run_query.py --query ecology:Q10 --format csv --output ecology_q10.csv
```

---

### Q11: 生态系统服务价值

**描述**: 服务类型、价值、受益群体、可持续性指标

**参数**: 无

**查询预览**:
```sparql
SELECT ?memo ?label ?validatesModel ?validatesAssumptions ?validationResult ?signatoryActuary ?date ?compliance
WHERE {
    ?memo a hfsco-act:ActuarialMemorandum .
    ?memo rdfs:label ?label .
    FILTER (LANG(?label) = 'zh' || LANG(?label) = 'en')
    OPTIONAL { ?memo hfsco-act:validatesModel ?validatesModel . }
    OPTIONAL { ?memo hfsco-act:validatesAssumptions ?validatesAssumptions . }
    OPTIONAL { ?memo hfsco-act:hasValidationResult ?validationResult . }
    OPTIONAL { ?memo hfsco-act:ha...
```

**运行命令**:
```bash
python sparql/run_query.py --query ecology:Q11 --format csv --output ecology_q11.csv
```

---

### Q12: 产业模式

**描述**: 文旅/农业/手工业、关联非遗、收入、就业、可持续性

**参数**: 无

**查询预览**:
```sparql
SELECT ?assumption ?label ?assumptionType ?validated ?memo ?passRate ?details
WHERE {
    ?assumption a hfsco-act:Level1AAssumption .
    ?assumption rdfs:label ?label .
    FILTER (LANG(?label) = 'zh' || LANG(?label) = 'en')
    OPTIONAL { ?assumption hfsco-act:hasAssumptionType ?assumptionType . }
    OPTIONAL { ?assumption hfsco-act:isValidated ?validated . }
    OPTIONAL { ?assumption hfsco-act:validatesAgainst ?memo . }
    OPTIONAL { ?assumption hfsco-act:hasPassRate ?passRate . }
    OPTI...
```

**运行命令**:
```bash
python sparql/run_query.py --query ecology:Q12 --format csv --output ecology_q12.csv
```

---

### Q13: 心理建构测度

**描述**: 心理安全感/场所依恋/归属感/认同感/社群凝聚力/社会资本/信任/互助/自治的定义、测度指标、关联结构

**参数**: 无

**查询预览**:
```sparql
SELECT ?construct ?label ?type ?definition ?measurementIndicators ?relatedConstructs
WHERE {
    ?construct a ?type .
    FILTER (?type IN (hfsco-eco:PsychologicalSecurity, hfsco-eco:PlaceAttachment, hfsco-eco:Belongingness,
                      hfsco-eco:Identity, hfsco-eco:SocialCohesion, hfsco-eco:SocialCapital,
                      hfsco-eco:Trust, hfsco-eco:MutualAid, hfsco-eco:SelfGovernance))
    ?construct rdfs:label ?label .
    FILTER (LANG(?label) = 'zh' || LANG(?label) = 'en')
  ...
```

**运行命令**:
```bash
python sparql/run_query.py --query ecology:Q13 --format csv --output ecology_q13.csv
```

---



## 运行所有查询

```bash
# 运行该领域所有查询并导出 CSV
for q in [{'id': 'Q1', 'name': '聚落人口姓氏风水林', 'description': '人口、姓氏、宗祠、风水林、坐标、海拔，按人口降序'}, {'id': 'Q2', 'name': '宗族谱系', 'description': '始祖、世系、族谱、族规、祠堂、所属聚落'}, {'id': 'Q3', 'name': '姓氏分布人口', 'description': '起源、人口、分布、主要聚居地，按人口降序'}, {'id': 'Q4', 'name': '家谱详情', 'description': '卷数、修次、收录人数、数字化状态、格式'}, {'id': 'Q5', 'name': '口述史', 'description': '受访者数、时长、语言、主题、数字化、转写状态'}, {'id': 'Q6', 'name': '风水林生态服务', 'description': '面积、树种、保护等级、调节微气候、庇护聚落'}, {'id': 'Q7', 'name': '祠堂建筑艺术', 'description': '面积、建筑风格、三雕、数字化、保护等级'}, {'id': 'Q8', 'name': '非遗项目保护', 'description': '级别、传承人、地点、濒危程度、保护措施、代表作'}, {'id': 'Q9', 'name': '集体记忆载体', 'description': '载体类型、内容主题、传承方式、社群'}, {'id': 'Q10', 'name': '治理模式', 'description': '自治章程、宗族调解、合作社、财务公开、事务公开'}, {'id': 'Q11', 'name': '生态系统服务价值', 'description': '服务类型、价值、受益群体、可持续性指标'}, {'id': 'Q12', 'name': '产业模式', 'description': '文旅/农业/手工业、关联非遗、收入、就业、可持续性'}, {'id': 'Q13', 'name': '心理建构测度', 'description': '心理安全感/场所依恋/归属感/认同感/社群凝聚力/社会资本/信任/互助/自治的定义、测度指标、关联结构'}]; do
  qid=$(echo $q | cut -d: -f2)
  python sparql/run_query.py --query ecology:$qid --format csv --output ecology_$qid.csv
done
```

## 参考

- [查询库概览](overview.md)
- [交互查询台](console.md)

查询元数据源文件：`sparql/query_catalog.json`。
