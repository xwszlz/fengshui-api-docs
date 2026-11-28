# 人文生态领域概览

> **命名空间**: `hfsco-eco: <http://huyanzhao.org/ontology/hfsco/ecology#>`  
> **核心类数**: 11  
> **对齐标准**: BFO 2.0、DUL  
> **源文件**: `src/ontology/ecology/ecology_core.ttl`

---

## 领域模型

```mermaid
classDiagram
    class Settlement {
        +hasPopulation: integer
        +hasSurname: string
        +hasClanHall: string
        +hasFengShuiForest: string
        +hasCoordinate: string
        +hasElevation: decimal
    }
    
    class Clan {
        +hasSurname: string
        +hasFounder: string
        +hasGenealogy: string
        +hasClanRules: string
        +hasSettlement: Settlement
    }
    
    class Surname {
        +hasOrigin: string
        +hasPopulation: string
        +hasDistribution: string
    }
    
    class Genealogy {
        +hasClan: Clan
        +hasVolumes: integer
        +hasRevisionCount: integer
    }
    
    class OralHistory {
        +hasInterviewees: integer
        +hasDuration: string
        +hasLanguage: string
    }
    
    class FengShuiForest {
        +hasArea: decimal
        +hasMainSpecies: string
        +hasProtectionLevel: string
    }
    
    class AncestralHall {
        +hasArea: decimal
        +hasArchitectureStyle: string
    }
    
    class IntangibleCulturalHeritage {
        +hasLevel: string
        +hasInheritor: string
        +hasLocation: string
        +hasEndangerment: string
    }
    
    class CollectiveMemory {
        +hasCarriers: string
        +hasThemes: string
        +hasTransmissionMethods: string
    }
    
    class Governance {
        +hasModel: string
        +hasCharter: boolean
        +hasMediation: boolean
        +hasCooperative: boolean
    }
    
    class EcosystemService {
        +hasType: string
        +hasValue: string
        +hasBeneficiaries: string
    }
    
    class IndustryPattern {
        +hasType: string
        +hasRelatedICH: string
        +hasRevenue: string
        +hasEmployment: string
    }
    
    %% 层级
    Settlement --|> hfsco:FengShuiEntity
    Clan --|> hfsco:FengShuiEntity
    Surname --|> hfsco:FengShuiEntity
    Genealogy --|> hfsco:FengShuiEntity
    OralHistory --|> hfsco:FengShuiEntity
    FengShuiForest --|> hfsco:FengShuiEntity
    AncestralHall --|> hfsco:FengShuiEntity
    IntangibleCulturalHeritage --|> hfsco:FengShuiEntity
    CollectiveMemory --|> hfsco:FengShuiEntity
    Governance --|> hfsco:FengShuiEntity
    EcosystemService --|> hfsco:FengShuiEntity
    IndustryPattern --|> hfsco:FengShuiEntity
    
    %% 跨领域关联
    Settlement ..> hfsco-geo:Village : 对应地理聚落
    Settlement ..> hfsco-yj:XueChang : 关联穴场
    FengShuiForest ..> hfsco-geo:FengShuiForest : 对应地理风水林
    Settlement ..> Clan : hasClan
    Clan ..> Surname : hasSurname
    Clan ..> Genealogy : hasGenealogy
    Settlement ..> AncestralHall : hasAncestralHall
    Settlement ..> FengShuiForest : hasFengShuiForest
    Settlement ..> OralHistory : hasOralHistory
    Settlement ..> CollectiveMemory : hasCollectiveMemory
    Settlement ..> Governance : hasGovernance
    FengShuiForest ..> EcosystemService : 提供服务
    IndustryPattern ..> IntangibleCulturalHeritage : 关联非遗
```

---

## 核心类清单

| 类 | 标签(中/英) | 关键属性 |
|------|-------------|----------|
| `Settlement` | 聚落 / Settlement | hasPopulation, hasSurname, hasClanHall, hasFengShuiForest |
| `Clan` | 宗族 / Clan | hasSurname, hasFounder, hasGenealogy, hasClanRules |
| `Surname` | 姓氏 / Surname | hasOrigin, hasPopulation, hasDistribution |
| `Genealogy` | 家谱 / Genealogy | hasClan, hasVolumes, hasRevisionCount |
| `OralHistory` | 口述史 / OralHistory | hasInterviewees, hasDuration, hasLanguage |
| `FengShuiForest` | 风水林 / FengShuiForest | hasArea, hasMainSpecies, hasProtectionLevel |
| `AncestralHall` | 祠堂 / AncestralHall | hasArea, hasArchitectureStyle |
| `IntangibleCulturalHeritage` | 非遗 / ICH | hasLevel, hasInheritor, hasLocation, hasEndangerment |
| `CollectiveMemory` | 集体记忆 / CollectiveMemory | hasCarriers, hasThemes, hasTransmissionMethods |
| `Governance` | 治理 / Governance | hasModel, hasCharter, hasMediation, hasCooperative |
| `EcosystemService` | 生态系统服务 / EcosystemService | hasType, hasValue, hasBeneficiaries |
| `IndustryPattern` | 产业模式 / IndustryPattern | hasType, hasRelatedICH, hasRevenue, hasEmployment |

---

## 核心关联

| 源 | 关系 | 目标 | 说明 |
|------|------|------|------|
| `Settlement` | `hasClan` | `Clan` | 聚落所属宗族 |
| `Settlement` | `hasSurname` | `Surname` | 聚落主姓氏 |
| `Settlement` | `hasClanHall` | `AncestralHall` | 宗祠 |
| `Settlement` | `hasFengShuiForest` | `FengShuiForest` | 护村林 |
| `Settlement` | `hasOralHistory` | `OralHistory` | 口述史 |
| `Settlement` | `hasCollectiveMemory` | `CollectiveMemory` | 集体记忆 |
| `Settlement` | `hasGovernance` | `Governance` | 治理模式 |
| `Clan` | `hasSurname` | `Surname` | 宗族姓氏 |
| `Clan` | `hasFounder` | - | 始祖 |
| `Clan` | `hasGenealogy` | `Genealogy` | 族谱 |
| `Clan` | `hasClanRules` | - | 族规 |
| `Clan` | `hasSettlement` | `Settlement` | 聚落地 |
| `Genealogy` | `hasClan` | `Clan` | 所属宗族 |
| `Genealogy` | `hasVolumes` | - | 卷数 |
| `Genealogy` | `hasRevisionCount` | - | 修次 |
| `FengShuiForest` | `protects` | `Settlement` | 庇护聚落 |
| `FengShuiForest` | `regulatesMicroclimate` | `Microclimate` | 调节微气候 |
| `IndustryPattern` | `hasRelatedICH` | `IntangibleCulturalHeritage` | 关联非遗 |

---

## 实例示例

| 实例 | 类型 | 关键信息 |
|------|------|----------|
| `settlement-longchuan` | Settlement | 人口3000、姓氏胡、宗祠胡氏宗祠、风水林龙川风水林 |
| `settlement-xidi` | Settlement | 人口1500、姓氏胡、宗祠敬爱堂、世界文化遗产 |
| `settlement-hongcun` | Settlement | 人口800、姓氏汪、月沼/南湖水系、世界文化遗产 |
| `clan-hu-longchuan` | Clan | 姓氏胡、始祖胡旺、族谱12卷、修5次 |
| `fengshui-forest-longchuan` | FengShuiForest | 面积15hm²、主树种樟树/枫杨、省级保护 |
| `ich-xiangqi` | ICH | 国家级、三雕技艺、传承人胡德松/汪永强 |

---

## 跨领域关联

| 本领域 | 关系 | 目标领域 | 示例 |
|--------|------|----------|------|
| `Settlement` | 对应 | `hfsco-geo:Village` | 地理聚落实体 |
| `Settlement` | 关联 | `hfsco-yj:XueChang` | 穴场选址 |
| `FengShuiForest` | 对应 | `hfsco-geo:FengShuiForest` | 地理风水林 |
| `Clan` | 传承 | `hfsco-yj:NaJia` | 纳甲起名 |
| `IndustryPattern` | 关联 | `hfsco-yj:AuspiciousnessLevel` | 文旅吉凶定位 |

---

## SPARQL 查询入口

- [聚落人口姓氏风水林](../sparql/ecology.md#q1-聚落人口姓氏风水林)
- [宗族谱系](../sparql/ecology.md#q2-宗族谱系)
- [风水林生态服务](../sparql/ecology.md#q6-风水林生态服务)
- [非遗项目保护](../sparql/ecology.md#q8-非遗项目保护)
- [古村落保护综合视图](../sparql/cross_domain.md#q3-古村落保护综合视图)