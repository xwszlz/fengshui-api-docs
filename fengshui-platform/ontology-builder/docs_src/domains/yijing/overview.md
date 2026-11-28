# 易学时空领域本体 (hfsco-yj)

> **核心定位**: 将传统易学时空理论（三元九运、纳甲、八卦、五行、河图洛书、紫白飞星、玄空飞星、穴场要素）形式化为可计算、可推理、可查询的语义模型。

---

## 领域概览

| 维度 | 说明 |
|------|------|
| **命名空间** | `hfsco-yj: <http://huyanzhao.org/ontology/hfsco/yijing#>` |
| **核心类数** | 74 |
| **关键实例** | 9 元运、8 卦气、60 纳甲、8 八卦、5 五行、5 吉凶等级、24 山、穴场案例 |
| **对齐标准** | BFO 2.0 (Process/Quality/Entity)、DUL (Role) |
| **源文件** | `src/ontology/yijing/yijing_core.ttl` |
| **SHACL 形状** | `config/shacl_shapes/yijing/yijing_shapes.ttl` |

---

## 核心概念模型

```mermaid
classDiagram
    class YuanYun {
        +hasTimeRange: xsd:string
        +hasGuaQi: GuaQi
        +periodNumber: xsd:integer
    }
    
    class GuaQi {
        +associatedDirection: string
        +associatedSeason: string
        +hasState: WangXiangXiuQiuSi
    }
    
    class NaJia {
        +heavenlyStem: string
        +earthlyBranch: string
        +naYin: string
        +element: WuXing
    }
    
    class BaGua {
        +trigram: string
        +element: WuXing
        +direction: string
        +family: string
        +binaryCode: string
    }
    
    class WuXing {
        +generates: WuXing
        +overcomes: WuXing
    }
    
    class XueChang {
        +hasAuspiciousnessLevel: AuspiciousnessLevel
        +faces: ErShiSiShan
        +hasMingTang: MingTang
        +hasShuiKou: ShuiKou
        +hasChaoAn: ChaoAn
        +hasCoordinate: string
        +hasElevation: decimal
    }
    
    class AuspiciousnessLevel {
        DaJi, Ji, Ping, Xiong, DaXiong
    }
    
    YuanYun --> GuaQi : hasGuaQi
    NaJia --> WuXing : element
    BaGua --> WuXing : element
    XueChang --> AuspiciousnessLevel : hasAuspiciousnessLevel
    XueChang --> ErShiSiShan : faces
    XueChang --> MingTang : hasMingTang
    XueChang --> ShuiKou : hasShuiKou
    XueChang --> ChaoAn : hasChaoAn
```

---

## 核心类详解

### 1. 元运

**三元九运**是风水时空理论的核心时间单位，每运20年，三元共180年。

| 运数 | 名称 | 时间范围 | 当令卦 | 旺方 | 零正神 |
|------|------|----------|--------|------|--------|
| 一 | 坎卦当令 | 1864-1883 | 坎卦 | 北 | 坎山 |
| 二 | 坤卦当令 | 1884-1903 | 坤卦 | 西南 | 坤山 |
| 三 | 震卦当令 | 1904-1923 | 震卦 | 东 | 震山 |
| 四 | 巽卦当令 | 1924-1943 | 巽卦 | 东南 | 巽山 |
| 五 | 中宫旺 | 1944-1963 | 中宫 | 中央 | 中宫 |
| 六 | 乾卦当令 | 1964-1983 | 乾卦 | 西北 | 乾山 |
| 七 | 兑卦当令 | 1984-2003 | 兑卦 | 西 | 兑山 |
| **八** | **艮卦当令** | **2004-2023** | **艮卦** | **东北** | **艮山** |
| 九 | 离卦当令 | 2024-2043 | 离卦 | 南 | 离山 |

**关键属性**:
- `hfsco:hasTimeRange`: "YYYY-MM-DD/YYYY-MM-DD"
- `hfsco-yj:hasGuaQi`: 关联卦气
- `hfsco-yj:periodNumber`: 1-9

### 2. 卦气

每个元运对应一个当令卦气，决定该时空的气场特质。

| 卦气 | 卦象 | 五行 | 方位 | 季节 | 象义 |
|------|------|------|------|------|------|
| 坎卦气 | ☵ | 水 | 北 | 冬 | 流动、智慧、肾 |
| 坤卦气 | ☷ | 土 | 西南 | 夏秋之交 | 厚载、包容、脾胃 |
| 震卦气 | ☳ | 木 | 东 | 春 | 动、生发、肝胆 |
| 巽卦气 | ☴ | 木 | 东南 | 春夏之交 | 入、顺、风 |
| 中宫气 | ☷ | 土 | 中央 | 四季 | 平衡、中正 |
| 乾卦气 | ☰ | 金 | 西北 | 秋 | 刚健、创造、肺 |
| 兑卦气 | ☱ | 金 | 西 | 秋 | 悦、泽、口舌 |
| **艮卦气** | **☶** | **土** | **东北** | **冬春之交** | **止、山、手指脾胃** |
| 离卦气 | ☲ | 火 | 南 | 夏 | 丽、文明、心眼 |

### 3. 纳甲

**六十甲子** = 10 天干 × 12 地支，每组合对应纳音五行。

| 序号 | 天干 | 地支 | 纳音 | 五行 | 典型应用 |
|------|------|------|------|------|----------|
| 1 | 甲 | 子 | 海中金 | 水 | 年命、日课 |
| 2 | 乙 | 丑 | 海中金 | 土 | 月将、时辰 |
| 3 | 丙 | 寅 | 炉中火 | 木 | 日课、时辰 |
| ... | ... | ... | ... | ... | ... |
| 60 | 癸 | 亥 | 大海水 | 水 | 年命、月将 |

**关键属性**:
- `hfsco-yj:heavenlyStem`: 天干
- `hfsco-yj:earthlyBranch`: 地支
- `hfsco-yj:naYin`: 纳音
- `hfsco-yj:element`: 五行归属

### 4. 八卦

| 卦名 | 卦象 | 二进制 | 五行 | 方位 | 先天序 | 后天序 | 家庭 | 象征 |
|------|------|--------|------|------|--------|--------|------|------|
| 乾 | ☰ | 111 | 金 | 西北 | 1 | 6 | 父 | 天、刚健 |
| 兑 | ☱ | 110 | 金 | 西 | 2 | 7 | 少女 | 泽、悦 |
| 离 | ☲ | 101 | 火 | 南 | 3 | 9 | 中女 | 火、文明 |
| 震 | ☳ | 100 | 木 | 东 | 4 | 3 | 长男 | 雷、动 |
| 巽 | ☴ | 011 | 木 | 东南 | 5 | 4 | 长女 | 风、入 |
| 坎 | ☵ | 010 | 水 | 北 | 6 | 1 | 中男 | 水、险 |
| 艮 | ☶ | 001 | 土 | 东北 | 7 | 8 | 少男 | 山、止 |
| 坤 | ☷ | 000 | 土 | 西南 | 8 | 2 | 母 | 地、顺 |

### 5. 五行

**生克关系**构成动态平衡系统：

```mermaid
graph LR
    Wood[木] -->|生| Fire[火]
    Fire[火] -->|生| Earth[土]
    Earth[土] -->|生| Metal[金]
    Metal[金] -->|生| Water[水]
    Water[水] -->|生| Wood[木]
    
    Wood[木] -.->|克| Earth[土]
    Earth[土] -.->|克| Water[水]
    Water[水] -.->|克| Fire[火]
    Fire[火] -.->|克| Metal[金]
    Metal[金] -.->|克| Wood[木]
```

**五行属性对照**:

| 五行 | 季节 | 方位 | 脏腑 | 颜色 | 味 | 情志 |
|------|------|------|------|------|----|----|
| 木 | 春 | 东 | 肝胆 | 绿 | 酸 | 怒 |
| 火 | 夏 | 南 | 心脑 | 红 | 苦 | 喜 |
| 土 | 长夏/四季 | 中央 | 脾胃 | 黄 | 甜 | 思 |
| 金 | 秋 | 西/西北 | 肺大肠 | 白 | 辛 | 忧 |
| 水 | 冬 | 北 | 肾膀胱 | 黑 | 咸 | 恐 |

### 6. 穴场

**核心空间单元**，整合龙脉、砂水、朝案、水口、明堂五要素。

| 属性 | 类型 | 说明 |
|------|------|------|
| `hfsco-yj:hasAuspiciousnessLevel` | AuspiciousnessLevel | 大吉/吉/平/凶/大凶 |
| `hfsco-yj:faces` | ErShiSiShan | 坐山朝向 |
| `hfsco-yj:hasMingTang` | MingTang | 明堂开阔度 |
| `hfsco-yj:hasShuiKou` | ShuiKou | 水口收紧/开阔 |
| `hfsco-yj:hasChaoAn` | ChaoAn | 朝山/案山 |
| `hfsco:hasCoordinate` | string | "lon,lat" 格式 |
| `hfsco:hasElevation` | decimal | 海拔米 |

**吉凶等级体系**:

| 等级 | 中文 | 英文 | 判断标准 |
|------|------|------|----------|
| DaJi | 大吉 | Great Auspicious | 龙真穴正、砂水有情、明堂开阔、水口收紧 |
| Ji | 吉 | Auspicious | 来龙有源、穴场结正、砂水朝应、水口有界 |
| Ping | 平 | Neutral | 来龙一般、穴场平正、砂水中和、水口平常 |
| Xiong | 凶 | Inauspicious | 来龙断绝、穴场偏陋、砂水反射、水口不收 |
| DaXiong | 大凶 | Great Inauspicious | 来龙恶煞、穴场凹陷、砂水直射、水口开阔 |

### 7. 二十四山

**罗盘核心刻度**，每山15°，分为坐山、朝向、零正神。

| 山名 | 方位角 | 卦属 | 五行 | 零神运 | 正神运 |
|------|--------|------|------|--------|--------|
| 子 | 0°/360° | 坎 | 水 | 一运 | 七运 |
| 癸 | 15° | 坎 | 水 | 一运 | 七运 |
| 丑 | 30° | 艮 | 土 | 八运 | 二运 |
| 艮 | 45° | 艮 | 土 | 八运 | 二运 |
| 寅 | 60° | 震 | 木 | 三运 | 九运 |
| 甲 | 75° | 震 | 木 | 三运 | 九运 |
| 卯 | 90° | 震 | 木 | 三运 | 九运 |
| 乙 | 105° | 巽 | 木 | 四运 | 六运 |
| 辰 | 120° | 巽 | 木 | 四运 | 六运 |
| 巽 | 135° | 巽 | 木 | 四运 | 六运 |
| 巳 | 150° | 离 | 火 | 九运 | 三运 |
| 丙 | 165° | 离 | 火 | 九运 | 三运 |
| 午 | 180° | 离 | 火 | 九运 | 三运 |
| 丁 | 195° | 坤 | 土 | 二运 | 八运 |
| 未 | 210° | 坤 | 土 | 二运 | 八运 |
| 坤 | 225° | 坤 | 土 | 二运 | 八运 |
| 申 | 240° | 乾 | 金 | 六运 | 四运 |
| 庚 | 255° | 乾 | 金 | 六运 | 四运 |
| 酉 | 270° | 兑 | 金 | 七运 | 一运 |
| 辛 | 285° | 兑 | 金 | 七运 | 一运 |
| 戌 | 300° | 乾 | 金 | 六运 | 四运 |
| 乾 | 315° | 乾 | 金 | 六运 | 四运 |
| 亥 | 330° | 坎 | 水 | 一运 | 七运 |
| 壬 | 345° | 坎 | 水 | 一运 | 七运 |

**关键规则**: 八运(艮卦当令)旺山旺向为 **艮山坤向、坤山艮向、震山巽向、巽山震向**。

---

## SPARQL 查询示例

### 查询八运穴场吉凶分布

```sparql
PREFIX hfsco-yj: <http://huyanzhao.org/ontology/hfsco/yijing#>
PREFIX hfsco: <http://huyanzhao.org/ontology/hfsco#>

SELECT ?xueChang ?label ?level ?mountain ?facing ?coordinate ?elevation
WHERE {
    ?xueChang a hfsco-yj:XueChang .
    ?xueChang rdfs:label ?label .
    ?xueChang hfsco-yj:hasAuspiciousnessLevel ?level .
    OPTIONAL {
        ?xueChang hfsco-yj:faces ?shan .
        ?shan hfsco-yj:mountain ?mountain .
        ?shan hfsco-yj:facing ?facing .
    }
    OPTIONAL { ?xueChang hfsco:hasCoordinate ?coordinate . }
    OPTIONAL { ?xueChang hfsco:hasElevation ?elevation . }
}
ORDER BY ?level ?label
```

### 查询六十甲子完整表

```sparql
PREFIX hfsco-yj: <http://huyanzhao.org/ontology/hfsco/yijing#>

SELECT ?naJia ?label ?heavenlyStem ?earthlyBranch ?naYin ?element
WHERE {
    ?naJia a hfsco-yj:NaJia .
    ?naJia rdfs:label ?label .
    ?naJia hfsco-yj:heavenlyStem ?heavenlyStem .
    ?naJia hfsco-yj:earthlyBranch ?earthlyBranch .
    ?naJia hfsco-yj:naYin ?naYin .
    ?naJia hfsco-yj:element ?element .
}
ORDER BY ?naJia
```

---

## SHACL 约束摘要

| 形状 | 目标类 | 关键约束 |
|------|--------|----------|
| `YuanYunShape` | YuanYun | 必须有 hasTimeRange、hasGuaQi |
| `GuaQiShape` | GuaQi | 必须有 associatedDirection、associatedSeason |
| `XueChangShape` | XueChang | 必须有 faces、hasMingTang、hasShuiKou、hasChaoAn、hasAuspiciousnessLevel |
| `ErShiSiShanShape` | ErShiSiShan | 必须符合命名正则、有 mountain/facing/period |
| `NaJiaShape` | NaJia | 必须有 heavenlyStem/earthlyBranch/naYin/element |

---

## 实例数据

查看完整实例: [instances/xue-chang-cases.md](instances/xue-chang-cases.md)

| 实例 | 标签 | 吉凶 | 坐山 | 朝向 | 元运 | 位置 |
|------|------|------|------|------|------|------|
| `xue-chang-longchuan` | 龙川古村落穴场 | 大吉 | 艮山 | 坤向 | 八运 | 安徽绩溪 |
| `xue-chang-xiong-an` | 雄安起步区穴场 | 大吉 | 坤山 | 艮向 | 八运 | 河北雄安 |

---

## 扩展指南

### 新增卦气状态

1. 在 `yijing_core.ttl` 添加 `WangXiangXiuQiuSi` 子类
2. 关联 `hfsco-yj:hasState` 到对应 GuaQi
3. 更新 `yijing_shapes.ttl` 约束
4. 补充实例数据

### 新增穴场案例

1. 创建 `hfsco-yj:XueChang` 实例
2. 填充五要素 (faces, mingTang, shuiKou, chaoAn)
3. 设置 `hasAuspiciousnessLevel`
4. 添加坐标和海拔
5. 关联案例研究 (`hfsco-ext:CaseStudy`)

---

## 参考文献

- 《周易》、《葬书》、《青囊经》、《青囊奥语》
- 《地理千金赋》、《青囊奥语》、《地理入门指掌诀》
- 《紫白诀》、《玄空飞星秘诀》、《三元九运秘诀》
- 胡焱照 30 年田野笔记、著作、讲稿全集