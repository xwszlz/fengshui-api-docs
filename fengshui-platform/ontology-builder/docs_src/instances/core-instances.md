# 核心实例清单

> HFSCO 本体中的核心命名个体实例。

---

## 统计概览

| 类型 | 实例数 | 覆盖领域 |
|------|--------|----------|
| `hfsco:FengShuiProcess` | 4 | 元运、卦气 |
| `hfsco:FengShuiQuality` | 5 | 吉凶等级、东北方吉庆 |
| `hfsco:FengShuiSite` | 1 | 穴场案例 |
| `hfsco:FengShuiEntity` | 14 | 跨领域实体 |
| `hfsco-ext:CaseStudy` | 30 | 案例研究 |
| `hfsco-ext:DataAsset` | 20+ | 数据资产 |
| **总计** | **100+** | **5 领域** |

---

## 核心实体实例

### 风水过程

| 实例 | 标签 | 类型 | 关键属性 |
|------|------|------|----------|
| `hfsco:yuan-yun-8` | 八元运 / Period 8 | `FengShuiProcess` | 时间范围 2004-2024, 关联 `auspicious-northeast` |
| `hfsco-yj:yuan-yun-1` ~ `yuan-yun-9` | 一元运 ~ 九元运 | `YuanYun` | 时间范围、当令卦气、旺方向 |

### 风水质量

| 实例 | 标签 | 类型 | 关键属性 |
|------|------|------|----------|
| `hfsco:auspicious-northeast` | 东北方吉庆 / Northeast Auspicious | `FengShuiQuality` | 吉凶等级: 大吉, 八运旺方 |
| `hfsco-yj:da-ji` | 大吉 / Great Auspicious | `DaJi` | 最高吉级 |
| `hfsco-yj:ji` | 吉 / Auspicious | `Ji` | 吉级 |
| `hfsco-yj:ping` | 平 / Neutral | `Ping` | 平级 |
| `hfsco-yj:xiong` | 凶 / Inauspicious | `Xiong` | 凶级 |
| `hfsco-yj:da-xiong` | 大凶 / Great Inauspicious | `DaXiong` | 极凶级 |

### 风水场所

| 实例 | 标签 | 类型 | 关键属性 |
|------|------|------|----------|
| `hfsco-yj:xue-chang-longchuan` | 龙川古村落穴场 | `XueChang` | 大吉, 艮山坤向, 坐标 118.12,29.85, 海拔 120.5m |
| `hfsco-yj:xue-chang-xiong-an` | 雄安起步区穴场 | `XueChang` | 大吉, 坤山艮向, 坐标 115.98,39.12, 海拔 15.3m |

---

## 领域实例统计

| 领域 | 实例数 | 主要类型 |
|------|--------|----------|
| 易学时空 | 45+ | YuanYun, GuaQi, NaJia, BaGua, WuXing, DaJi/Ji/Ping/Xiong/DaXiong, ErShiSiShan, XueChang, ChaoAn, MingTang, ShuiKou |
| 地理环境 | 25+ | Mountain, River, Lake, Pass, Basin, Plain, Sea, Fault, Karst, Danxia, Glacier, Desert, Geothermal, MineralDeposit, AgriculturalRegion, HumanLandscape |
| 人文生态 | 15+ | Settlement, Clan, Surname, Genealogy, OralHistory, FengShuiForest, AncestralHall, ICH, CollectiveMemory, Governance, EcosystemService |
| 精算生存 | 20+ | ChineseGrimAge, PhenoAge, DunedinPACE, LifeTable, ExperienceRate, MultiStateModel, ReserveFactor, SCRFactor, ActuarialModel, SurvivalModel, CohortData |
| 案例研究 | 30 | CaseStudy (龙川、雄安、长三角、紫金山、西安、成都等) |
| 数据资产 | 20+ | DataAsset (田野笔记、古籍语料、DEM、CKB、模型权重、精算因子、标准库、案例档案) |

---

## SPARQL 查询

```sparql
PREFIX hfsco: <http://huyanzhao.org/ontology/hfsco#>
PREFIX hfsco-yj: <http://huyanzhao.org/ontology/hfsco/yijing#>
PREFIX hfsco-geo: <http://huyanzhao.org/ontology/hfsco/geography#>
PREFIX hfsco-eco: <http://huyanzhao.org/ontology/hfsco/ecology#>
PREFIX hfsco-act: <http://huyanzhao.org/ontology/hfsco/actuarial#>
PREFIX hfsco-ext: <http://huyanzhao.org/ontology/hfsco/extension#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>

# 查询所有实例及其类型、标签
SELECT ?instance ?type ?label WHERE {
    ?instance a ?type .
    ?instance rdfs:label ?label .
    FILTER (STRSTARTS(STR(?type), "http://huyanzhao.org/ontology/hfsco"))
}
ORDER BY ?type ?label
```

---

## 实例命名规范

| 类型 | 格式 | 示例 |
|------|------|------|
| 领域实体 | `{domain}-{kebab-case}` | `hfsco-yj:xue-chang-longchuan` |
| 案例研究 | `case-{kebab-case}` | `hfsco-ext:case-longchuan-001` |
| 数据资产 | `asset-{kebab-case}` | `hfsco-ext:asset-fieldnotes-001` |
| 标准规范 | `std-{kebab-case}` | `hfsco-ext:std-gb-t-12345` |

> 所有实例必须包含: `rdfs:label` (中英双语)、`rdf:type`、关键业务属性