# 精算生存领域概览

> **命名空间**: `hfsco-act: <http://huyanzhao.org/ontology/hfsco/actuarial#>`  
> **核心类数**: 14  
> **对齐标准**: BFO 2.0、精算备忘录标准、Level 1A 假设框架  
> **源文件**: `src/ontology/actuarial/actuarial_core.ttl`

---

> **指标核验状态**：仓库记录的 Chinese-GrimAge C-index（0.87/0.871）及 Level 1A 10/10 尚无可复现的验证报告、计算脚本或精确来源引用。请将这些数值视为未独立核验的项目记录，不作为已验证结果。

## 领域模型

```mermaid
classDiagram
    class EpigeneticClock {
        +hasCIndex: decimal
        +hasTrainingCohort: string
        +hasCpGCount: integer
        +modelVersion: string
        +hasLevel1A: string
    }
    
    class ChineseGrimAge --|> EpigeneticClock
    class PhenoAge --|> EpigeneticClock
    class DunedinPACE --|> EpigeneticClock
    
    class LifeTable {
        +hasGender: string
        +hasAreaType: string
        +hasPeriod: string
        +hasSource: string
        +hasQx: boolean
        +hasLx: boolean
        +hasEx: boolean
    }
    
    class ExperienceRate {
        +hasAgeRange: string
        +hasGender: string
        +hasOccupationClasses: integer
        +hasRegions: integer
        +hasProducts: string
    }
    
    class ExperienceMortalityRate --|> ExperienceRate
    class ExperienceMorbidityRate --|> ExperienceRate
    class ExperienceLapseRate --|> ExperienceRate
    
    class MultiStateModel {
        +hasStates: string
        +hasTransitions: string
        +hasAssumption: string
        +hasUseCase: string
    }
    
    class ReserveFactor {
        +hasProduct: string
        +hasInterestRate: string
        +hasLifeTable: string
        +hasAgeRange: string
        +hasTermRange: string
    }
    
    class SCRFactor {
        +hasRiskModule: string
        +hasShockType: string
        +hasValue: string
        +hasApplicableProducts: string
        +hasAgeRange: string
    }
    
    class ActuarialAssumption {
        +hasType: string
        +hasRate: string
        +hasSource: string
        +hasApplicableScenario: string
    }
    
    class ActuarialModel {
        +hasLanguage: string
        +hasFeatures: string
        +hasValidationStatus: string
        +hasDeploymentEnv: string
        +modelVersion: string
    }
    
    class SurvivalModel {
        +hasCohort: string
        +hasCovariates: string
        +hasCIndex: decimal
        +hasLevel1A: string
        +hasOutcome: string
        +hasAlgorithm: string
    }
    
    class CohortData {
        +hasSize: integer
        +hasOmicsTypes: string
        +hasFollowupYears: integer
        +isAnonymized: boolean
        +hasAccessLevel: string
    }
    
    class ActuarialMemorandum {
        +validatesModel: ActuarialModel
        +validatesAssumptions: ActuarialAssumption
        +hasValidationResult: string
        +hasSignatoryActuary: string
        +hasDate: date
    }
    
    class Level1AAssumption {
        +hasAssumptionType: string
        +isValidated: boolean
        +validatesAgainst: ActuarialMemorandum
        +hasPassRate: string
    }
    
    %% 层级
    EpigeneticClock --|> hfsco:FengShuiEntity
    LifeTable --|> hfsco:FengShuiEntity
    ExperienceRate --|> hfsco:FengShuiEntity
    MultiStateModel --|> hfsco:FengShuiEntity
    ReserveFactor --|> hfsco:FengShuiEntity
    SCRFactor --|> hfsco:FengShuiEntity
    ActuarialAssumption --|> hfsco:FengShuiEntity
    ActuarialModel --|> hfsco:FengShuiEntity
    SurvivalModel --|> hfsco:FengShuiEntity
    CohortData --|> hfsco:FengShuiEntity
    ActuarialMemorandum --|> hfsco:FengShuiEntity
    Level1AAssumption --|> hfsco:FengShuiEntity
    
    %% 关联
    ChineseGrimAge --|> EpigeneticClock
    PhenoAge --|> EpigeneticClock
    DunedinPACE --|> EpigeneticClock
    
    ExperienceMortalityRate --|> ExperienceRate
    ExperienceMorbidityRate --|> ExperienceRate
    ExperienceLapseRate --|> ExperienceRate
    
    ActuarialMemorandum ..> ActuarialModel : validatesModel
    ActuarialMemorandum ..> ActuarialAssumption : validatesAssumptions
    Level1AAssumption ..> ActuarialMemorandum : validatesAgainst
```

---

## 核心类清单

### 表观遗传时钟 (3 类)

| 类 | 标签 | 关键指标 | 典型值 |
|------|------|----------|--------|
| `ChineseGrimAge` | Chinese-GrimAge | C-index 0.87, CpG 1030, Level 1A 10/10 | v2.0, CKB/CHARLS 训练 |
| `PhenoAge` | PhenoAge | C-index 0.82, 9 临床指标+年龄 | Levine 等人 2018 |
| `DunedinPACE` | DunedinPACE | 衰老速度, 生理年/历法年 | Dunedin Study 纵向数据 |

### 寿命表 (1 类)

| 类 | 标签 | 关键属性 |
|------|------|----------|
| `LifeTable` | 寿命表 | hasGender(男/女), hasAreaType(城镇/乡村), hasPeriod, hasSource |

**主要实例**: 中国第7次经验寿命表(2019-2021)、第6次(2010-2013)、2020人口寿命表

### 经验率 (3 类)

| 类 | 标签 | 维度 |
|------|------|------|
| `ExperienceMortalityRate` | 死亡率 | 年龄0-100、15职业类、7地区、6险种 |
| `ExperienceMorbidityRate` | 发病率 | 25种重疾、年龄0-80、男/女 |
| `ExperienceLapseRate` | 退保率 | 1-20保单年限、缴费期、渠道 |

### 模型与因子 (7 类)

| 类 | 标签 | 关键属性 |
|------|------|----------|
| `MultiStateModel` | 多状态模型 | hasStates, hasTransitions, hasAssumption |
| `ReserveFactor` | 储备因子 | hasProduct, hasInterestRate, hasLifeTable |
| `SCRFactor` | SCR因子 | hasRiskModule, hasShockType, hasValue |
| `ActuarialAssumption` | 精算假设 | hasType, hasRate, hasSource |
| `ActuarialModel` | 精算模型 | hasLanguage, hasFeatures, hasValidationStatus |
| `SurvivalModel` | 生存模型 | hasCohort, hasCovariates, hasCIndex, hasLevel1A |
| `CohortData` | 队列数据 | hasSize, hasOmicsTypes, hasFollowupYears |

### 治理与合规 (2 类)

| 类 | 标签 | 关键属性 |
|------|------|----------|
| `ActuarialMemorandum` | 精算备忘录 | validatesModel, validatesAssumptions, hasSignatoryActuary |
| `Level1AAssumption` | Level 1A 假设 | hasAssumptionType, isValidated, validatesAgainst |

---

## 关键实例

| 实例 | 类型 | 关键指标 |
|------|------|----------|
| `chinese-grimage-v2` | ChineseGrimAge | C-index 0.87, Level 1A 10/10, CpG 1030 |
| `china-life-table-7th` | LifeTable | 2019-2021, 男/女/城镇/乡村 |
| `exp-mortality-male` | ExperienceMortalityRate | 1000万+保单, 15职业类 |
| `msm-healthy-sick-dead` | MultiStateModel | 3状态, 马尔可夫/半马尔可夫 |
| `reserve-factor-term` | ReserveFactor | 定寿, 3.5%, 第7次寿命表 |
| `scr-factor-mortality` | SCRFactor | 死亡风险冲击+长寿风险冲击 |
| `model-valuations` | ActuarialModel | Prophet/MoSes/Python, GPV+CoC 6% |
| `survival-random-forest` | SurvivalModel | RSF/XGBoost/SuperLearner, C-index 0.87 |

---

## Level 1A 合规框架

| 假设类别 | 验证要求 | 通过标准 |
|----------|----------|----------|
| 死亡率改善 | 历史趋势拟合 | 置信区间覆盖 |
| 费用通胀 | CPI+溢价拟合 | 误差 < 5% |
| 投资收益 | 资产负债匹配 | 情景测试通过 |
| 退保率 | 动态退保模型 | 卡方检验 p>0.05 |
| 发病率 | 重疾定义一致性 | Kappa > 0.8 |
| 选择效应 | 反选择测试 | 非显著 |
| 费用比率 | 单位成本分析 | 行业基准对标 |
| 税务假设 | 税法变动情景 | 压力测试 |
| 监管资本 | C-ROST 二期标准 | 偿付能力充足率 > 100% |
| 模型风险 | 独立验证 | 独立精算师签署 |

---

## 跨领域关联

| 本领域 | 关系 | 目标领域 | 应用场景 |
|--------|------|----------|----------|
| `SurvivalModel` | 应用于 | `hfsco-ext:CaseStudy` | 选址决策寿命预测 |
| `CohortData` | 支撑 | `hfsco-ext:DataAsset` | CKB/CHARLS 数据资产 |
| `ActuarialModel` | 验证 | `hfsco-ext:Standard` | 精算备忘录合规 |
| `LifeTable` | 引用 | `hfsco-yj:YuanYun` | 元运周期寿命分析 |

---

## 合规标准对齐

| 标准 | 类 | 对齐方式 |
|------|------|----------|
| 中国精算师协会备忘录规范 | `ActuarialMemorandum` | 结构化字段映射 |
| C-ROSS 二期偿付能力 | `SCRFactor` | 标准公式因子映射 |
| Level 1A 假设框架 | `Level1AAssumption` | 10项假设结构化 |
| 中国经验寿命表 | `LifeTable` | 完整精算函数存储 |
| 行业经验率标准 | `ExperienceRate` | 多维分层存储 |

---

## SPARQL 查询入口

- [表观遗传时钟对比](../../sparql/actuarial.md#q1)
- [寿命表版本管理](../../sparql/actuarial.md#q2)
- [生存模型 C-index 排名](../../sparql/actuarial.md#q9-c-index)
- [Level 1A 10项假设](../../sparql/actuarial.md#q12-level-1a-10)
- [精算模型在风水规划中的应用](../../sparql/cross_domain.md#q4)