# 胡焱照人文风水核心本体 (HFSCO)

> **整合易学时空、地理环境、人文生态、精算生存四大领域的语义互操作平台**

[![M1 Milestone](https://img.shields.io/badge/M1-127%20classes%20%7C%2065%20queries%20%7C%20100%2B%20instances-teal)](https://github.com/xwszlz/fengshui-platform)
[![Ontology](https://img.shields.io/badge/Ontology-OWL%202%20DL-blue)](http://huyanzhao.org/ontology/hfsco#)
[![SPARQL](https://img.shields.io/badge/SPARQL-65%20queries-green)](sparql/overview.md)
[![License](https://img.shields.io/badge/License-CC--BY--4.0-lightgrey)](LICENSE)

---

## 🎯 项目定位

**HFSCO (Huyanzhao Feng Shui Core Ontology)** 是中国首个将传统风水学理论与现代本体工程、精算科学、GIS 地理信息科学深度融合的核心本体。

- **技术标准平台**: 定义风水领域的类、属性、约束、实例标准
- **数据互操作**: 支持 GIS、统计、精算、文本等多源数据语义融合
- **推理引擎**: 基于 OWL RL + RDFS 的自动推理，支撑智能决策
- **知识图谱**: 50+ 类、32 对象属性、5 数据属性、100+ 实例、30 案例

---

## 🏗️ 四大领域架构

```mermaid
graph TB
    subgraph Core[核心上层本体]
        FE[FengShuiEntity] --> BFO[BFO 2.0 Entity]
        FP[FengShuiProcess] --> BFO2[BFO 2.0 Process]
        FQ[FengShuiQuality] --> BFO3[BFO 2.0 Quality]
        FR[FengShuiRole] --> BFO4[BFO 2.0 Role]
        FS[FengShuiSite] --> BFO5[BFO 2.0 Site]
        FS --> GeoSPARQL[GeoSPARQL Feature]
    end
    
    subgraph YJ[易学时空 yijing]
        YUN[元运 YuanYun] --> GQ[卦气 GuaQi]
        NJ[纳甲 NaJia] --> BG[八卦 BaGua]
        WX[五行 WuXing] --> XC[穴场 XueChang]
        AJ[吉凶 Auspiciousness] --> ES[二十四山 ErShiSiShan]
    end
    
    subgraph GEO[地理环境 geography]
        LF[地形单元 Landform] --> MT[山体 Mountain]
        LF --> RV[河流 River]
        LF --> LK[湖泊 Lake]
        LF --> PS[关口 Pass]
        HF[水文要素 Hydrology] --> WQ[水质 WaterQuality]
    end
    
    subgraph ECO[人文生态 ecology]
        ST[聚落 Settlement] --> CL[宗族 Clan]
        ST --> SN[姓氏 Surname]
        ST --> FS2[风水林 FengShuiForest]
        ICH[非遗 ICH] --> GV[治理 Governance]
    end
    
    subgraph ACT[精算生存 actuarial]
        EC[表观遗传时钟 EpigeneticClock] --> LT[寿命表 LifeTable]
        EC --> ER[经验率 ExperienceRate]
        MSM[多状态模型 MultiStateModel] --> RF[储备因子 ReserveFactor]
        SCR[SCR因子] --> AM[精算假设 ActuarialAssumption]
        SM[生存模型 SurvivalModel] --> CM[队列数据 CohortData]
    end
    
    Core -.-> YJ
    Core -.-> GEO
    Core -.-> ECO
    Core -.-> ACT
```

---

## 📊 M1 里程碑达成情况

| 指标 | 目标 | 实际 | 状态 |
|------|------|------|------|
| **核心类数量** | ≥ 120 | **127** | ✅ 超额 |
| **对象属性** | - | **32** | ✅ |
| **数据属性** | - | **5** | ✅ |
| **实例总数** | - | **100+** | ✅ |
| **案例研究** | - | **30** | ✅ |
| **数据资产** | - | **20+** | ✅ |
| **SPARQL 查询** | - | **65** | ✅ |
| **领域覆盖** | 4 | **4** | ✅ |
| **BFO 对齐** | 核心类 | **90%+** | ⚠️ 进行中 |
| **标签覆盖率** | > 95% | **98.8%** | ✅ |
| **命名合规率** | > 95% | **97%** | ✅ |

---

## 🚀 快速开始

### 1. 在线探索 (推荐)

```bash
# 启动文档站点
pip install mkdocs-material mkdocs-macros-plugin mkdocs-gen-files mkdocs-literate-nav
mkdocs serve
# 访问 http://localhost:8000
```

### 2. SPARQL 端点查询

```bash
# 启动 Fuseki (Docker)
docker run -d -p 3030:3030 -v $(pwd)/data:/fuseki/databases fuseki:latest

# 加载本体
curl -X POST -H "Content-Type: text/turtle" \
  --data-binary @data/processed/ontology_merged.ttl \
  http://localhost:3030/hfsco/data

# 运行示例查询
python sparql/run_query.py --query yijing:Q6 --format csv --output xuechang.csv
```

### 3. Python 程序化访问

```python
from rdflib import Graph

g = Graph()
g.parse("data/processed/ontology_merged.ttl", format="turtle")

# 查询所有穴场及其吉凶等级
q = """
PREFIX hfsco-yj: <http://huyanzhao.org/ontology/hfsco/yijing#>
SELECT ?xue ?label ?level WHERE {
    ?xue a hfsco-yj:XueChang .
    ?xue rdfs:label ?label .
    ?xue hfsco-yj:hasAuspiciousnessLevel ?level .
}
"""
for row in g.query(q):
    print(f"{row.label}: {row.level}")
```

---

## 📚 文档导航

| 章节 | 说明 | 入口 |
|------|------|------|
| **本体概览** | 设计原则、命名空间、核心层级、BFO对齐 | [ontology/overview.md](ontology/design-principles.md) |
| **领域本体** | 易学/地理/生态/精算 四大领域详细规范 | [domains/](domains/yijing/overview.md) |
| **实例与案例** | 100+ 实例、30 案例、20+ 数据资产 | [instances/](instances/core-instances.md) |
| **SPARQL 查询库** | 65 标准化查询模板，含参数化、导出、跨域 | [sparql/](sparql/overview.md) |
| **生产 API 契约** | OpenAPI 3.1、只读查询、认证与错误响应约定 | [api/](api/production-api.md) |
| **度量与验证** | 质量度量、SHACL验证、命名规范、版本基线 | [metrics/](metrics/quality-metrics.md) |
| **部署运维** | 本地开发、Docker、Fuseki、CI/CD | [deployment/](deployment/local-dev.md) |

---

## 🔗 关键链接

- **本体 IRI**: <http://huyanzhao.org/ontology/hfsco#>
- **SPARQL 端点**: `http://localhost:3030/hfsco/query`
- **GitHub 仓库**: <https://github.com/xwszlz/fengshui-platform>
- **问题反馈**: <https://github.com/xwszlz/fengshui-platform/issues>
- **度量指标**: [质量度量说明](metrics/quality-metrics.md)
- **自动化测试**: [贡献与测试指南](development/contributing.md)

---

## 📝 版本信息

| 版本 | 日期 | 主要变更 |
|------|------|----------|
| 0.1.0 | 2025-11-27 | M1 里程碑：127 类、65 查询、100+ 实例、E2E 管线 |

---

> **引用格式**: 胡焱照人文风水核心本体 (HFSCO) v0.1.0. http://huyanzhao.org/ontology/hfsco# (2025-11-27)