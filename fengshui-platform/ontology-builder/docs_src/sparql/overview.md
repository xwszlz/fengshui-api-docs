# SPARQL 查询库概览

## 总览

HFSCO 提供 **65 个标准化 SPARQL 查询模板**，覆盖核心本体、四大领域、跨领域综合查询。

| 领域 | 查询数 | 文件 |
|------|--------|------|
| 核心 | 8 | `core/core_queries.sparql` |
| 易学时空 | 10 | `yijing/yijing_queries.sparql` |
| 地理环境 | 12 | `geography/geography_queries.sparql` |
| 人文生态 | 13 | `ecology/ecology_queries.sparql` |
| 精算生存 | 12 | `actuarial/actuarial_queries.sparql` |
| 跨领域 | 10 | `cross_domain/cross_domain_queries.sparql` |
| **总计** | **65** | - |

---

## 快速开始

### 1. 列出所有查询

```bash
python sparql/run_query.py --list
```

### 2. 执行查询

```bash
# 基础查询
python sparql/run_query.py --query core:Q1

# 带参数查询
python sparql/run_query.py --query cross_domain:Q1 --params '{"inputCaseId":"CASE-002"}'

# 导出 CSV
python sparql/run_query.py --query yijing:Q6 --format csv --output xuechang.csv

# 限制结果数
python sparql/run_query.py --query core:Q4 --limit 50
```

### 3. 在 Python 中嵌入

```python
from sparql.run_query import QueryRunner

runner = QueryRunner("http://localhost:3030/hfsco/query")
result = runner.execute("yijing:Q6", params={}, limit=100)
for row in result["results"]["bindings"]:
    print(row)
```

---

## 查询分类详解

### 核心查询 (`core:Q1-Q8`)

| ID | 名称 | 用途 | 关键变量 |
|----|------|------|----------|
| Q1 | 核心类层级及 BFO 对齐 | 本体浏览、导航 | class, parentClass, bfoAlignment |
| Q2 | 对象属性域范围 | 属性检查、建模 | property, domain, range, inverseOf |
| Q3 | 数据属性类型约束 | 属性检查 | property, domain, range, comment |
| Q4 | 所有实例及关键属性 | 实例浏览 | instance, types, coordinate, elevation |
| Q5 | 命名空间实体统计 | 统计分析 | namespace, count |
| Q6 | 必需标注完整性验证 | 质量检查 | entity, hasLabel, hasComment, hasSource |
| Q7 | 案例研究索引 | 案例浏览 | case, caseId, caseType, location |
| Q8 | 数据资产清单 | 资产管理 | asset, assetId, category, status |

### 易学时空查询 (`yijing:Q1-Q10`)

| ID | 名称 | 参数 | 用途 |
|----|------|------|------|
| Q1 | 九元运完整信息 | - | 时间范围、卦气、旺方向 |
| Q2 | 指定元运卦气状态 | `inputYuanYun` | 给定元运查询卦气详情 |
| Q3 | 六十甲子完整表 | - | 天干/地支/纳音/五行 |
| Q4 | 八卦象义 | - | 卦象/五行/方位/家庭/二进制 |
| Q5 | 五行生克关系图谱 | - | 生/克有向图 |
| Q6 | 穴场吉凶等级及坐向 | - | 穴场全要素 + 吉凶等级 |
| Q7 | 二十四山元运吉凶 | - | 山向/元运/吉凶/卦气五行 |
| Q8 | 空间邻近查询 | - | 坐标匹配邻近要素 |
| Q9 | 吉凶等级层级及实例 | - | 五级体系 + 对应实例 |
| Q10 | 河图洛书/九宫/紫白/玄空 | - | 关联卦气/八卦/数字 |

### 地理环境查询 (`geography:Q1-Q12`)

| ID | 名称 | 用途 |
|----|------|------|
| Q1 | 地形单元层级 | 父类链路、海拔、地质、植被 |
| Q2 | 山体详细信息 | 海拔/坐标/地质/植被，按海拔降序 |
| Q3 | 河流系统 | 长度/流域/源头入海口/流入关系/水质 |
| Q4 | 水文网络拓扑 | property path 上下游传递闭包 |
| Q5 | 湖泊水库信息 | 面积/坐标/水质/来流出流/所属流域 |
| Q6 | 关口垭口 | 海拔/连接区域/战略意义 |
| Q7 | 盆地平原农业区划 | 面积/作物制度/主要作物/人口 |
| Q8 | 地质断层构造带 | 长度/走向/倾角/活动性/地震风险 |
| Q9 | 特殊地貌 | 喀斯特/丹霞/冰川/沙漠：坐标/岩性/保护等级 |
| Q10 | 地热矿产资源 | 温度/储量/资源类型/开发状态/经济价值 |
| Q11 | 空间范围查询 | 经纬度范围内要素 |
| Q12 | 人文景观/聚落/建筑 | 坐标/海拔/建筑风格/保护等级/世界遗产 |

### 人文生态查询 (`ecology:Q1-Q13`)

| ID | 名称 | 用途 |
|----|------|------|
| Q1 | 聚落人口姓氏风水林 | 人口/姓氏/宗祠/风水林/坐标，按人口降序 |
| Q2 | 宗族谱系 | 始祖/世系/族谱/族规/祠堂/所属聚落 |
| Q3 | 姓氏分布人口 | 起源/人口/分布/主要聚居地 |
| Q4 | 家谱详情 | 卷数/修次/收录人数/数字化状态 |
| Q5 | 口述史 | 受访者/时长/语言/主题/数字化/转写 |
| Q6 | 风水林生态服务 | 面积/树种/保护等级/调节微气候/庇护聚落 |
| Q7 | 祠堂建筑艺术 | 面积/建筑风格/三雕/数字化/保护等级 |
| Q8 | 非遗项目保护 | 级别/传承人/地点/濒危程度/保护措施/代表作 |
| Q9 | 集体记忆载体 | 载体类型/内容主题/传承方式/社群 |
| Q10 | 治理模式 | 自治章程/宗族调解/合作社/财务公开 |
| Q11 | 生态系统服务价值 | 服务类型/价值/受益群体/可持续性指标 |
| Q12 | 产业模式 | 文旅/农业/手工业/关联非遗/收入/就业 |
| Q13 | 心理建构测度 | 安全感/依恋/归属感/认同感/凝聚力/社会资本 |

### 精算生存查询 (`actuarial:Q1-Q12`)

| ID | 名称 | 用途 |
|----|------|------|
| Q1 | 表观遗传时钟对比 | Chinese-GrimAge/PhenoAge/DunedinPACE 的 C-index/队列/CpG数 |
| Q2 | 寿命表版本管理 | 性别/城乡/期间/来源/完整精算函数 |
| Q3 | 经验率多维查询 | 死亡率/发病率/退保率按年龄/性别/职业/地区/险种 |
| Q4 | 多状态模型 | 状态定义/转移关系/假设类型/用途 |
| Q5 | 储备因子 | 产品/预定利率/寿命表/年龄段/缴费期间 |
| Q6 | SCR 风险因子 | 风险模块/冲击类型/因子值/适用产品/年龄段 |
| Q7 | 精算假设管理 | 类型/比率/来源/适用场景/更新时间 |
| Q8 | 精算模型部署 | 实现语言/功能/验证状态/部署环境/版本 |
| Q9 | 生存模型 C-index 排名 | 队列/协变量/C-index/Level 1A/输出指标/算法 |
| Q10 | 队列数据资产 | 规模/组学类型/随访年限/脱敏状态/访问权限/格式 |
| Q11 | 精算备忘录验证 | 关联模型/假设/验证结果/签署精算师/日期/合规 |
| Q12 | Level 1A 10项假设 | 假设类型/验证状态/关联备忘录/通过率/详情 |

### 跨领域综合查询 (`cross_domain:Q1-Q10`)

| ID | 名称 | 参数 | 用途 |
|----|------|------|------|
| Q1 | 案例全景视图 | `inputCaseId` | 理论/地理/生态/精算/数据资产全关联 |
| Q2 | 穴场-地理-生态-吉凶关联 | - | 穴场+附近山川/河流/聚落/风水林/明堂水口朝案 |
| Q3 | 古村落保护综合视图 | - | 聚落/宗族/风水林/祠堂/非遗/文旅/案例理论 |
| Q4 | 精算模型在风水规划中的应用 | - | 生存模型 C-index/Level 1A 在选址案例中的应用 |
| Q5 | 元运周期与环境变化关联 | - | 各元运的气候/地质/聚落/人口代理指标 |
| Q6 | 数据资产血缘追踪 | - | 原始数据→模型→案例全链路 |
| Q7 | 风水质量传播路径 | - | 龙脉→穴场→聚落→产业→人口健康因果链 |
| Q8 | 标准合规检查 | - | 案例/模型/数据/生存模型合规状态与缺口 |
| Q9 | 知识图谱统计摘要 | - | 类/属性/实例/案例/资产/穴场/聚落/模型计数 |
| Q10 | SPARQL 端点健康检查 | - | 本体/实例/案例/资产加载情况自检 |

---

## 参数化查询说明

### 参数格式

查询文件中使用 `VALUES` 或注释标记参数：

```sparql
# 参数: ?inputCaseId (如 "CASE-002")
VALUES ?inputCaseId { "CASE-002" }
```

运行时传参：

```bash
python sparql/run_query.py --query cross_domain:Q1 \
  --params '{"inputCaseId":"CASE-002"}' \
  --output case_002.json
```

### 常用参数表

| 参数 | 类型 | 示例 | 适用查询 |
|------|------|------|----------|
| `inputCaseId` | String | `"CASE-002"` | cross_domain:Q1 |
| `inputYuanYun` | URI | `hfsco-yj:yuan-yun-8` | yijing:Q2 |
| `minLon,maxLon,minLat,maxLat` | Float | `117.5,119.0,29.0,30.5` | geography:Q11 |

---

## 输出格式

| 格式 | 适用场景 | 命令示例 |
|------|----------|----------|
| JSON | 程序化处理、API 返回 | `--format json` |
| CSV | Excel 分析、报表制作 | `--format csv --output result.csv` |
| TSV | 大数据导入、管道处理 | `--format tsv` |

---

## 性能优化建议

1. **加 LIMIT**: 测试时加 `--limit 100`
2. **早 FILTER**: WHERE 早期过滤减少结果集
3. **避免 SELECT ***: 只查需要的变量
4. **索引利用**: Fuseki 自动为 `rdfs:label`、`rdf:type` 建立索引
5. **Property Path 谨慎**: `flowsInto+` 可能爆炸，必要时限制深度

---

## 查询目录元数据

完整元数据见: [sparql/query_catalog.json](../sparql/query_catalog.json)

包含：查询 ID、名称、描述、参数定义、文件路径、所属领域。