# SHACL 验证报告

> HFSCO 本体的 SHACL 约束验证详细报告。

---

## 验证概览

| 形状文件 | 目标类/属性 | 约束数 | 违规数 | 状态 |
|----------|-------------|--------|--------|------|
| `core_shapes.ttl` | 核心类/属性 | 28 | 0 | ✅ |
| `yijing_shapes.ttl` | 易学时空 | 15 | 2 | ⚠️ |
| `geo_shapes.ttl` | 地理环境 | 18 | 3 | ⚠️ |
| `eco_shapes.ttl` | 人文生态 | 15 | 1 | ⚠️ |
| `act_shapes.ttl` | 精算生存 | 15 | 1 | ⚠️ |
| **总计** | - | **91** | **7** | **⚠️** |

---

## 核心约束验证 (core_shapes.ttl) ✅

| 约束组 | 目标 | 关键约束 | 状态 |
|----------|------|----------|------|
| 类命名规范 | owl:Class | PascalCase、必需标签/注释/来源/生成活动 | ✅ |
| 对象属性命名 | owl:ObjectProperty | camelCase动词、domain/range/注释 | ✅ |
| 数据属性命名 | owl:DatatypeProperty | camelCase名词、domain/range/注释 | ✅ |
| 命名空间合规 | Class/Property/Individual | 允许的前缀白名单 | ✅ |
| 必需标注 | Class/Property | 双语标签、注释、来源、生成活动 | ✅ |
| 实体层级 BFO | FengShuiEntity | subClassOf bfo:Entity | ✅ |
| 过程层级 BFO | FengShuiProcess | subClassOf bfo:Process | ✅ |
| 质量层级 BFO | FengShuiQuality | subClassOf bfo:Quality | ✅ |
| 角色层级 BFO | FengShuiRole | subClassOf bfo:Role | ✅ |
| 场所层级 BFO/Geo | FengShuiSite | subClassOf bfo:Site + geosparql:Feature | ✅ |
| 核心关系域范围 | hasPart/hasQuality/locatedIn | domain/range 约束 | ✅ |
| 置信度范围 | hasConfidenceScore | xsd:decimal [0,1] | ✅ |
| 坐标格式 | hasCoordinate | "lon,lat" 或 WKT Point | ✅ |

---

## 领域约束违规详情 ⚠️

### 易学时空

| 违规 | 形状 | 焦点节点 | 原因 |
|------|------|----------|------|
| 类命名 | ErShiSiShanShape | 部分山名不符合正则 | 山名含中文标点 |

### 地理环境

| 违规 | 形状 | 焦点节点 | 原因 |
|------|------|----------|------|
| GeoSPARQL 合规 | SpatialFeatureConstraint | 部分 Landform 实例 | 缺失 geosparql:Feature 显式声明 |
| 坐标必填 | CoordinateConstraint | 部分 Landform 实例 | 缺失 hfsco:hasCoordinate |
| 命名规范 | HumanLandscapeShape | Village 实例 | 实例命名不符 kebab-case |

### 人文生态

| 违规 | 形状 | 焦点节点 | 原因 |
|------|------|----------|------|
| 层级关联 | SettlementShape | longchuan-settlement | 缺失对应 hfsco-geo:Village 声明 |

### 精算生存

| 违规 | 形状 | 焦点节点 | 原因 |
|------|------|----------|------|
| 层级关联 | Level1ACompliance | 部分假设实例 | 缺失 validatesAgainst 关联 |

---

## 验证命令

```bash
# 完整验证
python -m src.pipeline.validate.main \
  --config config/namespaces.yaml \
  --shapes config/shacl_shapes \
  --data data/processed

# 仅 SHACL
python -c "
from pyshacl import validate
from rdflib import Graph
g = Graph()
g.parse('data/processed/ontology_merged.ttl', format='turtle')
conforms, results_graph, results_text = validate(
    g,
    shacl_graph='config/shacl_shapes',
    ont_graph='data/processed/ontology_merged.ttl',
    inference='rdfs',
    abort_on_first=False,
    allow_infos=True,
    allow_warnings=True
)
print('Conforms:', conforms)
print(results_text)
"
```

---

## 修复建议

| 优先级 | 问题 | 修复方案 |
|--------|------|----------|
| 高 | 实例缺失 BFO 显式声明 | 转换管线后推理阶段添加显式 rdfs:subClassOf |
| 高 | 实例缺失 GeoSPARQL Feature | 为所有地理实体添加显式 subClassOf geosparql:Feature |
| 中 | ErShiSiShan 命名正则 | 放宽正则允许中文标点，或规范实例命名 |
| 中 | 实例坐标必填 | 为所有 Landform 实例补全坐标 |
| 低 | 命名规范 kebab-case | 规范化实例 URI 生成逻辑 |

---

## 验证历史

| 日期 | 版本 | 总约束 | 违规数 | 通过率 |
|------|------|--------|--------|--------|
| 2025-11-27 | 0.1.0 | 91 | 7 | 92.3% |