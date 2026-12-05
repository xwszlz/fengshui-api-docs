# 精算生存领域查询 查询模板

> 文件: `actuarial/actuarial_queries.sparql`
> 说明: 表观遗传时钟、寿命表、经验率、多状态模型、储备因子、SCR因子、精算假设、精算模型、生存模型、队列数据、备忘录、Level 1A
> 查询数: 12

---

## 查询列表

### Q1: 表观遗传时钟对比

**描述**: Chinese-GrimAge/PhenoAge/DunedinPACE 的 C-index、训练队列、CpG数、版本、Level 1A

**参数**: 无

**查询预览**:
```sparql
...
```

**运行命令**:
```bash
python sparql/run_query.py --query actuarial:Q1 --format csv --output actuarial_q1.csv
```

---

### Q2: 寿命表版本管理

**描述**: 性别、城乡、期间、来源、完整精算函数

**参数**: 无

**查询预览**:
```sparql
# 查询穴场及其地理环境、生态特征、吉凶等级的综合关联...
```

**运行命令**:
```bash
python sparql/run_query.py --query actuarial:Q2 --format csv --output actuarial_q2.csv
```

---

### Q3: 经验率多维查询

**描述**: 死亡率/发病率/退保率按年龄/性别/职业/地区/险种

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
python sparql/run_query.py --query actuarial:Q3 --format csv --output actuarial_q3.csv
```

---

### Q4: 多状态模型

**描述**: 状态定义、转移关系、假设类型、用途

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
python sparql/run_query.py --query actuarial:Q4 --format csv --output actuarial_q4.csv
```

---

### Q5: 储备因子

**描述**: 产品、预定利率、寿命表、年龄段、缴费期间

**参数**: 无

**查询预览**:
```sparql
# 查询各元运期间的气候/地理/生态/人文变化...
```

**运行命令**:
```bash
python sparql/run_query.py --query actuarial:Q5 --format csv --output actuarial_q5.csv
```

---

### Q6: SCR 风险因子

**描述**: 风险模块、冲击类型、因子值、适用产品、年龄段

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
python sparql/run_query.py --query actuarial:Q6 --format csv --output actuarial_q6.csv
```

---

### Q7: 精算假设管理

**描述**: 类型、比率、来源、适用场景、更新时间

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
python sparql/run_query.py --query actuarial:Q7 --format csv --output actuarial_q7.csv
```

---

### Q8: 精算模型部署

**描述**: 实现语言、功能、验证状态、部署环境、版本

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
python sparql/run_query.py --query actuarial:Q8 --format csv --output actuarial_q8.csv
```

---

### Q9: 生存模型 C-index 排名

**描述**: 队列、协变量、C-index、Level 1A 10/10、输出指标、算法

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
python sparql/run_query.py --query actuarial:Q9 --format csv --output actuarial_q9.csv
```

---

### Q10: 队列数据资产

**描述**: 规模、组学类型、随访年限、脱敏状态、访问权限、格式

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
python sparql/run_query.py --query actuarial:Q10 --format csv --output actuarial_q10.csv
```

---

### Q11: 精算备忘录验证

**描述**: 关联模型/假设、验证结果、签署精算师、日期、合规状态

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
python sparql/run_query.py --query actuarial:Q11 --format csv --output actuarial_q11.csv
```

---

### Q12: Level 1A 10项假设

**描述**: 假设类型、验证状态、关联备忘录、通过率、详情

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
python sparql/run_query.py --query actuarial:Q12 --format csv --output actuarial_q12.csv
```

---



## 运行所有查询

```bash
# 运行该领域所有查询并导出 CSV
for q in [{'id': 'Q1', 'name': '表观遗传时钟对比', 'description': 'Chinese-GrimAge/PhenoAge/DunedinPACE 的 C-index、训练队列、CpG数、版本、Level 1A'}, {'id': 'Q2', 'name': '寿命表版本管理', 'description': '性别、城乡、期间、来源、完整精算函数'}, {'id': 'Q3', 'name': '经验率多维查询', 'description': '死亡率/发病率/退保率按年龄/性别/职业/地区/险种'}, {'id': 'Q4', 'name': '多状态模型', 'description': '状态定义、转移关系、假设类型、用途'}, {'id': 'Q5', 'name': '储备因子', 'description': '产品、预定利率、寿命表、年龄段、缴费期间'}, {'id': 'Q6', 'name': 'SCR 风险因子', 'description': '风险模块、冲击类型、因子值、适用产品、年龄段'}, {'id': 'Q7', 'name': '精算假设管理', 'description': '类型、比率、来源、适用场景、更新时间'}, {'id': 'Q8', 'name': '精算模型部署', 'description': '实现语言、功能、验证状态、部署环境、版本'}, {'id': 'Q9', 'name': '生存模型 C-index 排名', 'description': '队列、协变量、C-index、Level 1A 10/10、输出指标、算法'}, {'id': 'Q10', 'name': '队列数据资产', 'description': '规模、组学类型、随访年限、脱敏状态、访问权限、格式'}, {'id': 'Q11', 'name': '精算备忘录验证', 'description': '关联模型/假设、验证结果、签署精算师、日期、合规状态'}, {'id': 'Q12', 'name': 'Level 1A 10项假设', 'description': '假设类型、验证状态、关联备忘录、通过率、详情'}]; do
  qid=$(echo $q | cut -d: -f2)
  python sparql/run_query.py --query actuarial:$qid --format csv --output actuarial_$qid.csv
done
```

## 参考

- [查询库概览](overview.md)
- [交互查询台](console.md)

查询元数据源文件：`sparql/query_catalog.json`。
