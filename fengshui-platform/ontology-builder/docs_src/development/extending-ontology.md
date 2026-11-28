# 扩展本体指南

## 扩展原则

| 原则 | 说明 |
|------|------|
| **最小化变更** | 复用现有类/属性，避免重复定义 |
| **标准对齐** | 新增类必须对齐 BFO/GeoSPARQL/DUL 等标准 |
| **语义完整** | 必需标注：双语标签、注释、来源、生成活动 |
| **命名合规** | 严格遵循 PascalCase/camelCase/kebab-case 规范 |
| **可追溯** | 每个新增元素必须有 `dcterms:source` 和 `prov:wasGeneratedBy` |

---

## 新增领域类步骤

### 1. 确定领域归属

| 领域 | 命名空间 | 适用场景 |
|------|----------|----------|
| 易学时空 | `hfsco-yj` | 元运、卦气、纳甲、八卦、穴场等 |
| 地理环境 | `hfsco-geo` | 山川、河流、地质、气候、人文景观 |
| 人文生态 | `hfsco-eco` | 聚落、宗族、非遗、治理、心理建构 |
| 精算生存 | `hfsco-act` | 表观遗传时钟、寿命表、经验率、模型 |
| 核心扩展 | `hfsco-ext` | 案例、数据资产、标准、通用实例 |

### 2. 编辑源文件

```turtle
# 编辑对应领域的 TTL 文件
# 例如：src/ontology/yijing/yijing_core.ttl

@prefix hfsco-yj: <http://huyanzhao.org/ontology/hfsco/yijing#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix bfo: <http://purl.obolibrary.org/obo/bfo/2.0#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix prov: <http://www.w3.org/ns/prov#> .

hfsco-yj:NewConcept a owl:Class ;
    rdfs:label "新概念"@zh, "New Concept"@en ;
    rdfs:comment "定义：...；约束：...；示例：..."@zh ;
    rdfs:subClassOf hfsco-yj:ParentClass ;
    rdfs:subClassOf bfo:Entity ;  # 必需：BFO 对齐
    dcterms:source "《青囊经》/专家评审/数据集ID" ;
    prov:wasGeneratedBy "OntologyEngineer:v0.1.1:2025-11-28" .
```

### 3. 必需标注清单

```turtle
# 每个新增类/属性必须包含：

# 1. 双语标签 (强制)
rdfs:label "中文标签"@zh, "English Label"@en ;

# 2. 注释 (强制)
rdfs:comment "定义：...；约束：...；示例：..."@zh ;

# 3. 来源 (强制)
dcterms:source "《青囊经》/专家评审会议纪要/数据集ID" ;

# 4. 生成活动 (强制)
prov:wasGeneratedBy "OntologyEngineer:v0.1.1:2025-11-28" ;

# 5. BFO 对齐 (类强制)
rdfs:subClassOf bfo:Entity ;  # 或 Process/Quality/Role/Site

# 6. 域范围 (属性强制)
rdfs:domain hfsco:FengShuiEntity ;
rdfs:range hfsco:FengShuiEntity ;
```

### 4. 运行验证

```bash
# 1. 语法检查
python -c "
from rdflib import Graph
g = Graph()
g.parse('src/ontology/yijing/yijing_core.ttl', format='turtle')
print('语法正确，三元组数:', len(g))
"

# 2. 完整管线验证
python run_full_pipeline.py

# 3. 运行测试
pytest tests/regression/test_regression.py::TestOntologyVersioning::test_class_iri_stability -v
pytest tests/regression/test_regression.py::TestSHACLShapesRegression -v
```

---

## 新增属性步骤

### 对象属性

```turtle
hfsco-yj:newObjectProperty a owl:ObjectProperty ;
    rdfs:label "新对象属性"@zh, "New Object Property"@en ;
    rdfs:comment "定义：...；域：...；范围：..."@zh ;
    rdfs:domain hfsco-yj:ParentClass ;
    rdfs:range hfsco-yj:ChildClass ;
    owl:inverseOf hfsco-yj:inverseProperty ;  # 如适用
    owl:transitiveProperty true ;  # 如适用
    dcterms:source "专家定义" ;
    prov:wasGeneratedBy "OntologyEngineer:v0.1.1:2025-11-28" .
```

### 数据属性

```turtle
hfsco-yj:newDataProperty a owl:DatatypeProperty ;
    rdfs:label "新数据属性"@zh, "New Data Property"@en ;
    rdfs:comment "定义：...；类型：xsd:string/decimal/date"@zh ;
    rdfs:domain hfsco-yj:ParentClass ;
    rdfs:range xsd:string ;  # 或 xsd:decimal, xsd:date, xsd:boolean
    dcterms:source "专家定义" ;
    prov:wasGeneratedBy "OntologyEngineer:v0.1.1:2025-11-28" .
```

---

## 新增实例步骤

```turtle
# 在 data/raw/structured/instances_*.ttl 中添加

hfsco-yj:new-instance-001 a hfsco-yj:ConceptClass, owl:NamedIndividual ;
    rdfs:label "实例标签"@zh, "Instance Label"@en ;
    rdfs:comment "实例描述"@zh ;
    # 关键业务属性
    hfsco-yj:hasKeyProperty "值" ;
    hfsco:hasCoordinate "118.12,29.85" ;
    hfsco:hasElevation "120.5"^^xsd:decimal ;
    # 必需标注
    dcterms:source "田野调查记录/专家判断" ;
    prov:wasGeneratedBy "FieldSurvey:2025-11-28" .
```

---

## 修改现有元素

### 修改类定义

```bash
# 1. 编辑源文件
# 2. 运行完整管线
python run_full_pipeline.py

# 3. 检查回归测试
pytest tests/regression/test_regression.py::TestOntologyVersioning::test_class_iri_stability -v
pytest tests/regression/test_regression.py::TestSHACLShapesRegression -v
```

### 修改属性定义

```bash
# 注意：修改域/范围可能影响现有实例
# 必须运行完整验证管线
python run_full_pipeline.py

# 检查 SHACL 验证
# 检查实例是否仍满足域范围约束
```

---

## 版本发布流程

### 1. 更新版本号

```bash
# pyproject.toml
version = "0.1.1"

# mkdocs.yml
extra:
  version: "0.1.1"
```

### 2. 更新变更日志

```markdown
# docs_src/development/changelog.md

## [0.1.1] - 2025-11-28

### 新增
- 新增 `hfsco-yj:NewConcept` 类，对应《青囊经》新概念
- 新增 `hfsco-yj:newObjectProperty` 属性
- 新增 5 个穴场案例实例

### 修复
- 修复 `hasAuspiciousnessLevel` 类型推断错误
- 修复 `ErShiSiShan` 实例命名规范

### 变更
- 更新 `YuanYun` 时间范围精度
- 优化 `XueChang` 五要素关联
```

### 3. 打标签发布

```bash
git tag -a v0.1.1 -m "v0.1.1: 新增概念、修复类型推断"
git push origin v0.1.1
```

---

## 回归测试清单

| 测试项 | 命令 | 预期结果 |
|--------|------|----------|
| 语法解析 | `python -c "g.parse('src/ontology/yijing/yijing_core.ttl')"` | 无异常 |
| 管线完整性 | `python run_full_pipeline.py` | 无错误 |
| 单元测试 | `pytest tests/unit/ -v` | 全部通过 |
| 回归测试 | `pytest tests/regression/ -v` | 全部通过 |
| 集成测试 | `pytest tests/integration/ -v` | 全部通过 |
| SHACL 验证 | 管线中验证 | 违规 ≤ 基线 |
| 度量报告 | `python src/tools/ontology_metrics/main.py` | 指标 ≥ 基线 |
| 文档构建 | `mkdocs build` | 无错误 |

---

## 常见问题

| 问题 | 解决方案 |
|------|----------|
| 新增类 SHACL 报错缺少 BFO 对齐 | 添加 `rdfs:subClassOf bfo:Entity` (或 Process/Quality/Role/Site) |
| 属性域范围报错 | 检查 `rdfs:domain` 和 `rdfs:range` 是否指向正确的类 |
| 实例命名不合规 | 使用 kebab-case: `new-instance-001` |
| 标签缺失中英文 | 每个 `rdfs:label` 必须包含 `@zh` 和 `@en` |
| 来源标注缺失 | 每个元素必须有 `dcterms:source` |
| 版本冲突 | 运行 `pytest tests/regression/ -v` 定位 IRI 变更 |