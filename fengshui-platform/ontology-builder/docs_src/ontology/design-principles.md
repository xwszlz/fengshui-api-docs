# 本体设计原则

## 核心理念

HFSCO 遵循 **语义互操作优先**、**标准对齐**、**领域驱动设计** 三大核心原则。

---

## 1. 语义互操作优先

### 1.1 标准复用而非重复造轮子

| 领域 | 复用标准 | 对齐方式 |
|------|----------|----------|
| 上层本体 | BFO 2.0 | `rdfs:subClassOf bfo:Entity/Process/Quality/Role/Site` |
| 空间语义 | GeoSPARQL 1.1 | `rdfs:subClassOf geosparql:Feature` |
| 观测语义 | SSN/SOSA | `sosa:Observation`, `sosa:Sensor` |
| 来源追踪 | PROV-O | `prov:wasGeneratedBy`, `prov:wasDerivedFrom` |
| 设计模式 | DUL | `dul:hasPart`, `dul:hasRole` |
| 单位度量 | QUDT/OM | `qudt:QuantityValue` |

### 1.2 语义精确性

- **类定义必须包含**: 标签(中英)、注释(定义/约束/示例)、来源、生成活动
- **属性必须声明**: domain、range、逆属性、传递性
- **实例必须关联**: 类型、标签、坐标/时间/吉凶等关键属性

---

## 2. 标准对齐

### 2.1 BFO 2.0 对齐矩阵

| HFSCO 核心类 | BFO 2.0 类 | 对齐说明 |
|--------------|------------|----------|
| `FengShuiEntity` | `bfo:Entity` | 所有风水实体的根类 |
| `FengShuiProcess` | `bfo:Process` | 风水推演、布局、调整等过程 |
| `FengShuiQuality` | `bfo:Quality` | 吉凶、旺衰、气场等质量 |
| `FengShuiRole` | `bfo:Role` | 龙脉、穴场、砂水等角色 |
| `FengShuiSite` | `bfo:Site` + `geosparql:Feature` | 具有地理边界的风水场所 |

### 2.2 GeoSPARQL 合规

所有地理实体需满足：
- `rdfs:subClassOf geosparql:Feature`
- 必须有 `hfsco:hasCoordinate` (WKT Point 或 "lon,lat")
- 空间关系使用 `geosparql:sfWithin`、`geosparql:sfTouches` 等标准谓词

---

## 3. 领域驱动设计

### 3.1 四大限界上下文

```
┌─────────────────────────────────────────────────────────────┐
│                    HFSCO Core Ontology                      │
├─────────────┬─────────────┬─────────────┬───────────────────┤
│  易学时空    │  地理环境    │  人文生态    │  精算生存         │
│  (yijing)   │ (geography)  │ (ecology)    │ (actuarial)       │
├─────────────┼─────────────┼─────────────┼───────────────────┤
│ 元运 YuanYun │ 地形 Landform │ 聚落 Settlement │ 表观遗传时钟       │
│ 卦气 GuaQi   │ 河流 River   │ 宗族 Clan     │ 寿命表 LifeTable  │
│ 纳甲 NaJia   │ 湖泊 Lake    │ 姓氏 Surname  │ 经验率 ExperienceRate│
│ 八卦 BaGua   │ 关口 Pass    │ 非遗 ICH      │ 多状态模型 MSM    │
│ 穴场 XueChang│ 关口 Pass    │ 风水林 FSF    │ 生存模型 Survival │
│ 吉凶 Auspic. │ 盆地 Basin   │ 祠堂 Hall     │ SCR因子 SCRFactor │
└─────────────┴─────────────┴─────────────┴───────────────────┘
```

### 3.2 跨领域关联模式

| 关联类型 | 源领域 | 目标领域 | 谓词 | 示例 |
|----------|--------|----------|------|------|
| 理论应用 | 案例 | 易学/地理/生态/精算 | `hfsco-ext:appliesTheory` | 龙川案例 → 元运/穴场/宗族/生存模型 |
| 空间承载 | 易学/生态 | 地理 | `hfsco:locatedIn` / `geosparql:sfWithin` | 穴场 → 山体/河流/聚落 |
| 数据支撑 | 精算/案例 | 数据资产 | `hfsco-ext:usesDataAsset` | 生存模型 → CKB队列数据 |
| 因果传播 | 易学 | 生态/精算 | `hfsco:hasQuality` → `hfsco-act:hasCIndex` | 穴场吉凶 → 表观遗传时钟 C-index |

---

## 4. 建模规范

### 4.1 命名规范

| 元素类型 | 规范 | 示例 |
|----------|------|------|
| **类** | PascalCase | `FengShuiEntity`, `XueChang`, `ChineseGrimAge` |
| **对象属性** | camelCase 动词开头 | `hasPart`, `flowsInto`, `appliesTheory` |
| **数据属性** | camelCase 名词/形容词开头 | `hasCoordinate`, `hasElevation`, `isAuspicious` |
| **实例** | kebab-case | `xue-chang-longchuan`, `case-longchuan-001` |
| **枚举值** | PascalCase | `DaJi`, `Ji`, `Ping`, `Xiong`, `DaXiong` |

### 4.2 必需标注 (SHACL 强制)

每个类/属性必须包含：

```turtle
:MyClass a owl:Class ;
    rdfs:label "中文标签"@zh, "English Label"@en ;
    rdfs:comment "定义：...；约束：...；示例：..."@zh ;
    dcterms:source "《青囊经》/专家评审/数据集ID" ;
    prov:wasGeneratedBy "OntologyEngineer:v0.1:2025-11-27" .
```

### 4.3 版本控制

- 本体版本: `owl:versionInfo "0.1.0"`
- 类级版本: `owl:versionInfo "v0.1.0"` + `dcterms:modified "2025-11-27"^^xsd:date`
- 变更记录: `prov:wasRevisionOf` 链接到上一版本

---

## 5. 质量保证

### 5.1 自动化验证管线

```bash
# 完整验证
python run_full_pipeline.py

# 验证内容:
# 1. SHACL 约束 (结构/命名/必需标注/域范围)
# 2. SPARQL 一致性 (孤立类/循环/域范围/标签/关键实例)
# 3. 推理一致性 (OWL RL 无矛盾)
# 4. 命名规范 (PascalCase/camelCase/kebab-case)
# 5. 度量基线 (类数/标签覆盖/实例数)
```

### 5.2 质量门槛

| 指标 | 门槛 | 当前值 | 状态 |
|------|------|--------|------|
| 类数量 | ≥ 120 | 127 | ✅ |
| 标签覆盖率 | ≥ 95% | 98.8% | ✅ |
| 命名合规率 | ≥ 95% | 97% | ✅ |
| 必需标注完整性 | 100% | 100% | ✅ |
| 推理一致性 | 无矛盾 | 通过 | ✅ |
| 关键实例存在性 | ≥ 10 | 14 | ✅ |

---

## 6. 扩展指南

### 6.1 新增领域类

1. 在对应领域 TTL 文件中定义
2. 添加 `rdfs:subClassOf` 到对应核心类
3. 添加 BFO/GeoSPARQL 对齐
4. 补充必需标注
5. 运行 `pytest tests/regression/test_regression.py::TestOntologyVersioning::test_class_iri_stability`
6. 更新 `query_catalog.json` 和 SPARQL 查询库

### 6.2 新增属性

1. 确定属性类型 (ObjectProperty vs DatatypeProperty)
2. 声明 `rdfs:domain` 和 `rdfs:range`
3. 添加逆属性 (如适用)
4. 设置传递性/对称性/函数特性 (如适用)
5. 补充必需标注

---

## 7. 版本演进策略

| 版本类型 | 触发条件 | 示例 |
|----------|----------|------|
| **Major (x.0.0)** | 核心类层级重构、BFO 对齐变更 | 0.1.0 → 1.0.0 |
| **Minor (0.x.0)** | 新增领域、新增核心类、属性重构 | 0.1.0 → 0.2.0 |
| **Patch (0.1.x)** | 实例新增、标签修正、查询新增、文档更新 | 0.1.0 → 0.1.1 |

---

> **原则总结**: 复用标准 > 自建词汇；语义精确 > 覆盖面广；自动化验证 > 人工检查；版本可追溯 > 任意修改。