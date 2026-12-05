# SPARQL 查询库 (SPARQL Query Library)

胡焱照人文风水核心本体 (HFSCO) 的标准化 SPARQL 查询模板集合。

## 目录结构

```
sparql/
├── core/                    # 核心本体通用查询
│   └── core_queries.sparql
├── yijing/                  # 易学时空领域查询
│   └── yijing_queries.sparql
├── geography/               # 地理环境领域查询
│   └── geography_queries.sparql
├── ecology/                 # 人文生态领域查询
│   └── ecology_queries.sparql
├── actuarial/               # 精算生存领域查询
│   └── actuarial_queries.sparql
├── cross_domain/            # 跨领域综合查询
│   └── cross_domain_queries.sparql
├── run_query.py             # 查询运行器
├── query_catalog.json       # 查询元数据目录
└── README.md                # 本文件
```

## 查询分类概览

| 领域 | 文件 | 查询数 | 主要用途 |
|------|------|--------|----------|
| 核心 | core_queries.sparql | 8 | 本体浏览、实例管理、案例/资产索引 |
| 易学时空 | yijing_queries.sparql | 10 | 元运/卦气/纳甲/穴场/吉凶/二十四山 |
| 地理环境 | geography_queries.sparql | 12 | 山川/河流/水文/地质/空间/人文景观 |
| 人文生态 | ecology_queries.sparql | 13 | 聚落/宗族/非遗/治理/生态服务/心理建构 |
| 精算生存 | actuarial_queries.sparql | 12 | 表观遗传时钟/寿命表/经验率/生存模型/SCR |
| 跨领域 | cross_domain_queries.sparql | 10 | 案例全景/穴场关联/古村落/精算应用/数据血缘 |

**总计: 65 个标准化查询模板**

## 使用方法

### 1. 直接在 Fuseki/GraphDB 中运行

```bash
# 复制查询到 SPARQL 端点执行
cat sparql/yijing/yijing_queries.sparql | grep -A 50 "Q1:"
```

### 2. 使用 Python 运行器

```bash
# 列出所有可用查询
python sparql/run_query.py --list

# 运行特定查询
python sparql/run_query.py --query core:Q1

# 运行带参数的查询
python sparql/run_query.py --query yijing:Q2 --params '{"inputYuanYun": "hfsco-yj:yuan-yun-8"}'

# 导出结果为 CSV / TSV
python sparql/run_query.py --query cross_domain:Q1 --format csv --output results.csv
python sparql/run_query.py --query cross_domain:Q1 --format tsv --output results.tsv
```

`--list` 只读取本地查询目录，不连接端点。执行查询和 `--health` 会访问指定的 SPARQL 端点；默认端点为 `http://localhost:3030/hfsco/query`。

### 3. 在代码中嵌入

```python
from sparql.run_query import QueryRunner

runner = QueryRunner("http://localhost:3030/hfsco/query")
result = runner.execute(
    "yijing", "Q2", params={"inputYuanYun": "hfsco-yj:yuan-yun-8"}
)
for row in result.get("results", {}).get("bindings", []):
    print(row)
```

## 查询命名规范

```
{领域}:{编号}:{简短描述}
```

示例:
- `core:Q1` - 核心类层级查询
- `yijing:Q6` - 穴场吉凶等级查询
- `geography:Q4` - 水文网络拓扑
- `ecology:Q1` - 聚落人口统计
- `actuarial:Q9` - 生存模型 C-index 排名
- `cross_domain:Q2` - 穴场-地理-生态关联

## 参数化查询

部分查询支持参数（在文件中用 `VALUES` 或注释标记）：

| 查询 | 参数 | 类型 | 示例 |
|------|------|------|------|
| yijing:Q2 | `inputYuanYun` | URI | `hfsco-yj:yuan-yun-8` |
| cross_domain:Q1 | `inputCaseId` | String | `"CASE-002"` |
| geography:Q11 | `minLon,maxLon,minLat,maxLat` | Float | `117.5,119.0,29.0,30.5` |

## 常用前缀

所有查询文件已预定义标准前缀：

```sparql
PREFIX hfsco: <http://huyanzhao.org/ontology/hfsco#>
PREFIX hfsco-yj: <http://huyanzhao.org/ontology/hfsco/yijing#>
PREFIX hfsco-geo: <http://huyanzhao.org/ontology/hfsco/geography#>
PREFIX hfsco-eco: <http://huyanzhao.org/ontology/hfsco/ecology#>
PREFIX hfsco-act: <http://huyanzhao.org/ontology/hfsco/actuarial#>
PREFIX hfsco-ext: <http://huyanzhao.org/ontology/hfsco/extension#>
PREFIX bfo: <http://purl.obolibrary.org/obo/bfo/2.0#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX dcterms: <http://purl.org/dc/terms/>
PREFIX prov: <http://www.w3.org/ns/prov#>
PREFIX geosparql: <http://www.opengis.net/ont/geosparql#>
```

## 扩展指南

### 添加新查询

1. 在对应领域文件中追加查询
2. 遵循注释格式：`# -----------------------------------------------------------------------------`
3. 更新 `query_catalog.json` 元数据
4. 添加测试用例（可选）

### 查询模板结构

```sparql
# -----------------------------------------------------------------------------
# Q{N}: {简短标题}
# -----------------------------------------------------------------------------
# 描述: {功能描述}
# 参数: {参数说明}
# -----------------------------------------------------------------------------
SELECT ?var1 ?var2 ...
WHERE {
    ...
}
ORDER BY ...
```

## 性能建议

1. **使用 LIMIT**: 测试时加 `LIMIT 100`
2. **避免 SELECT ***: 只查询需要的变量
3. **使用 FILTER 尽早过滤**: 在 WHERE 早期减少结果集
4. **利用索引**: Fuseki/GraphDB 自动为 rdfs:label、rdf:type 建立索引
5. **Property Path 谨慎**: `flowsInto+` 可能导致爆炸式增长，必要时限制深度

## 部署到 Fuseki

```bash
# 启动 Fuseki (已在 docker-compose.yml 中配置)
docker-compose up -d fuseki

# 加载本体
curl -X POST -H "Content-Type: text/turtle" \
  --data-binary @data/processed/ontology_merged.ttl \
  http://localhost:3030/hfsco/data

# 验证加载
curl "http://localhost:3030/hfsco/query?query=SELECT%20(COUNT(*)%20AS%20%3Fc)%20WHERE%20%7B%20%3Fs%20a%20owl%3AClass%20%7D"
```

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2025-11-27 | 初始版本：65 个查询模板覆盖 6 大领域 |

## 维护者

- 本体工程团队
- 知识图谱应用组