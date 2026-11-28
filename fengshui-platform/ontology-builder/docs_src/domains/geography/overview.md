# 地理环境领域概览

> **命名空间**: `hfsco-geo: <http://huyanzhao.org/ontology/hfsco/geography#>`  
> **核心类数**: 21  
> **对齐标准**: BFO 2.0、GeoSPARQL 1.1  
> **源文件**: `src/ontology/geography/geography_core.ttl`

---

## 领域模型

```mermaid
classDiagram
    class Landform {
        +hasCoordinate: string
        +hasElevation: decimal
        +hasGeology: string
        +hasVegetation: string
    }
    
    class HydrologyFeature {
        +hasCoordinate: string
        +hasLength: decimal
        +hasDrainageArea: decimal
        +hasWaterQuality: string
    }
    
    class Mountain --|> Landform
    class Hill --|> Landform
    class Valley --|> Landform
    class Gorge --|> Valley
    class Pass --|> Landform
    class Basin --|> Landform
    class Plain --|> Landform
    class AgriculturalRegion --|> Landform
    
    class River --|> HydrologyFeature
    class Lake --|> HydrologyFeature
    class Spring --|> HydrologyFeature
    class WaterMouth --|> HydrologyFeature
    class Sea --|> HydrologyFeature
    
    class Fault
    class Karst
    class Danxia
    class Glacier
    class Desert
    class Geothermal
    class MineralDeposit
    
    class HumanLandscape
    class Village --|> HumanLandscape
    class Building --|> HumanLandscape
    class Tower --|> Building
    
    class QiField
    class Microclimate --|> QiField
    class Vegetation
    class FengShuiForest --|> Vegetation
    
    Landform --|> geosparql:Feature
    HydrologyFeature --|> geosparql:Feature
    HumanLandscape --|> geosparql:Feature
    Village --|> hfsco-eco:Settlement
    
    River ..> River : flowsInto
    Landform ..> Landform : surrounds
    Landform ..> Landform : facesTowards
    FengShuiForest ..> HumanLandscape : protects
    FengShuiForest ..> Microclimate : regulatesMicroclimate
```

---

## 核心类清单

### 地形单元 (7 类)

| 类 | 标签 | 父类 | 关键属性 |
|------|------|------|----------|
| `Landform` | 地形单元 | `geosparql:Feature` | hasCoordinate, hasElevation, hasGeology, hasVegetation |
| `Mountain` | 山体 | `Landform` | hasElevation (>200m), hasGeology, hasVegetation |
| `Hill` | 丘陵 | `Landform` | hasElevation (50-200m) |
| `Valley` | 山谷 | `Landform` | - |
| `Gorge` | 峡谷 | `Valley` | - |
| `Pass` | 关口/垭口 | `Landform` | hasElevation, connectsRegion |
| `Basin` | 盆地 | `Landform` | hasArea |
| `Plain` | 平原 | `Landform` | hasArea |

### 水文要素 (5 类)

| 类 | 标签 | 父类 | 关键属性 |
|------|------|------|----------|
| `HydrologyFeature` | 水文要素 | `geosparql:Feature` | hasCoordinate |
| `River` | 河流 | `HydrologyFeature` | hasLength, hasDrainageArea, flowsInto, hasWaterQuality |
| `Lake` | 湖泊 | `HydrologyFeature` | hasArea, hasWaterQuality, hasInFlow, hasOutFlow |
| `Spring` | 泉眼 | `HydrologyFeature` | - |
| `WaterMouth` | 水口 | `HydrologyFeature` + `hfsco-yj:ShuiKou` | - |
| `Sea` | 海域 | `HydrologyFeature` | - |

### 特殊地貌 (6 类)

| 类 | 标签 | 父类 | 关键属性 |
|------|------|------|----------|
| `Fault` | 断层 | `hfsco-geo:Fault` | hasLength, hasStrike, hasDip, hasActivity |
| `Karst` | 喀斯特 | `Landform` | hasRockType (石灰岩) |
| `Danxia` | 丹霞 | `Landform` | hasRockType (红层砂岩砾岩) |
| `Glacier` | 冰川 | `Landform` | hasElevation, hasArea |
| `Desert` | 沙漠 | `Landform` | hasArea |
| `Geothermal` | 地热 | `hfsco-geo:Geothermal` | hasTemperature, hasCapacity |
| `MineralDeposit` | 矿产 | `hfsco-geo:MineralDeposit` | hasResourceType, hasReserve |
| `AgriculturalRegion` | 农业区划 | `Landform` | hasCropSystem, hasMainCrops |

### 人文景观 (4 类)

| 类 | 标签 | 父类 | 关键属性 |
|------|------|------|----------|
| `HumanLandscape` | 人文景观 | `geosparql:Feature` + `hfsco:FengShuiEntity` | - |
| `Village` | 传统聚落 | `HumanLandscape` + `hfsco-eco:Settlement` | hasCoordinate, hasElevation |
| `Building` | 建筑 | `HumanLandscape` | hasArchitectureStyle |
| `Tower` | 塔楼 | `Building` | - |

### 气候生态 (4 类)

| 类 | 标签 | 父类 | 关键属性 |
|------|------|------|----------|
| `QiField` | 气场 | `hfsco:FengShuiQuality` | - |
| `Microclimate` | 微气候 | `QiField` | - |
| `Vegetation` | 植被 | `hfsco:FengShuiEntity` | - |
| `FengShuiForest` | 风水林 | `Vegetation` | protects, regulatesMicroclimate |

---

## 空间关系

| 关系 | 定义域 | 值域 | 说明 |
|------|--------|------|------|
| `flowsInto` | `HydrologyFeature` | `HydrologyFeature` | 河流流向，支持传递闭包 |
| `surrounds` | `Landform` | `Landform` | 环绕关系 |
| `facesTowards` | `Landform` | `Landform` | 朝向关系 |
| `protects` | `FengShuiForest` | `HumanLandscape` | 风水林庇护聚落 |
| `regulatesMicroclimate` | `FengShuiForest` | `Microclimate` | 风水林调节微气候 |

---

## GeoSPARQL 合规

| 要求 | 实现状态 |
|------|----------|
| 所有地理要素 `rdfs:subClassOf geosparql:Feature` | ✅ 完成 |
| 坐标使用 WKT Point 或 "lon,lat" | ✅ `hfsco:hasCoordinate` |
| 空间关系使用标准谓词 | ✅ 使用自定义谓词映射到 GeoSPARQL |
| 拓扑关系支持 | ⚠️ 需外部 GIS 引擎支持 |

---

## 实例示例

| 实例 | 类型 | 坐标 | 海拔 | 备注 |
|------|------|------|------|------|
| `mountain-huangshan` | Mountain | 118.17,30.13 | 1864m | 世界双遗产 |
| `river-yangtze` | River | 121.48,31.23 | - | 6300km |
| `lake-tai` | Lake | 120.22,31.16 | - | 2338 km² |
| `pass-shanghaiguan` | Pass | 119.75,40.01 | 10m | 长城东端 |

---

## SPARQL 查询入口

- [地形单元层级](../sparql/geography.md#q1-地形单元层级)
- [山体详细信息](../sparql/geography.md#q2-山体详细信息)
- [河流系统](../sparql/geography.md#q3-河流系统)
- [水文网络拓扑](../sparql/geography.md#q4-水文网络拓扑)
- [空间范围查询](../sparql/geography.md#q11-空间范围查询)