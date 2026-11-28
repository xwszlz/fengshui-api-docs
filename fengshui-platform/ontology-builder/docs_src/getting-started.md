# 快速开始指南

## 环境要求

- Python 3.11+
- Docker 20.10+ (用于 Fuseki/Neo4j/GraphDB)
- Git
- 8GB+ 内存推荐

## 1. 克隆与安装

```bash
git clone https://github.com/xwszlz/fengshui-platform.git
cd fengshui-platform/ontology-builder

# 创建虚拟环境
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 安装文档工具
pip install mkdocs-material mkdocs-macros-plugin mkdocs-gen-files mkdocs-literate-nav
```

## 2. 启动基础设施

```bash
# 启动 Docker 栈 (Fuseki + Neo4j + GraphDB + MinIO + PostgreSQL + Redis + Elasticsearch)
docker-compose up -d

# 验证服务
curl http://localhost:3030/$/ping  # Fuseki
curl http://localhost:7474       # Neo4j
curl http://localhost:7200       # GraphDB
```

## 3. 运行本体构建管线

```bash
# 完整管线: 抽取 → 转换 → 验证
python run_full_pipeline.py

# 或分步运行
python -m src.pipeline.extract.main --config config/namespaces.yaml --input data/raw --output data/interim
python -m src.pipeline.transform.main --config config/namespaces.yaml --input data/interim --output data/processed
python -m src.pipeline.validate.main --config config/namespaces.yaml --shapes config/shacl_shapes --data data/processed
```

## 4. 加载到三元组存储

```bash
# 加载到 Fuseki
curl -X POST -H "Content-Type: text/turtle" \
  --data-binary @data/processed/ontology_merged.ttl \
  http://localhost:3030/hfsco/data

# 验证加载
curl "http://localhost:3030/hfsco/query?query=SELECT%20(COUNT(*)%20AS%20%3Fc)%20WHERE%20%7B%20%3Fs%20a%20owl%3AClass%20%7D"
```

## 5. 运行测试

```bash
# 单元 + 回归测试
pytest tests/unit/ tests/regression/ -v

# 集成测试
pytest tests/integration/ -v

# 全部测试
pytest tests/ -v --tb=short
```

## 6. 生成文档站点

```bash
mkdocs serve
# 访问 http://localhost:8000
```

## 7. 运行 SPARQL 查询

```bash
# 列出所有查询
python sparql/run_query.py --list

# 执行查询
python sparql/run_query.py --query yijing:Q6 --format csv --output xuechang.csv

# 带参数查询
python sparql/run_query.py --query cross_domain:Q1 --params '{"inputCaseId":"CASE-002"}'
```

## 常见问题

| 问题 | 解决方案 |
|------|----------|
| `ModuleNotFoundError: rdflib` | `pip install -r requirements.txt` |
| Docker 启动失败 | 检查端口占用: `netstat -ano | findstr :3030` |
| 管线报错 `MemoryError` | 减少 jieba 缓存或增加内存 |
| SPARQL 端点连接失败 | 确认 Fuseki 运行: `docker ps | grep fuseki` |
| 测试失败 `MemoryError` | 单独运行: `pytest tests/unit/test_extract.py -v` |

## 目录结构速览

```
ontology-builder/
├── config/                    # 配置文件
│   ├── namespaces.yaml        # 命名空间前缀
│   └── shacl_shapes/          # SHACL 约束形状
├── src/
│   ├── ontology/              # 本体源文件 (TTL)
│   ├── pipeline/              # ETV 管线代码
│   └── tools/                 # 度量等工具
├── data/
│   ├── raw/                   # 原始数据
│   ├── interim/               # 抽取中间结果
│   └── processed/             # 最终本体 + 度量报告
├── tests/                     # 测试套件
├── sparql/                    # SPARQL 查询库
├── scripts/                   # 文档生成脚本
├── docs_src/                  # MkDocs 源文档
├── mkdocs.yml                 # MkDocs 配置
├── run_full_pipeline.py       # 完整管线入口
├── requirements.txt           # Python 依赖
└── docker-compose.yml         # 基础设施编排
```

## 下一步

- 阅读 [本体设计原则](ontology/design-principles.md)
- 探索 [领域本体规范](domains/yijing/overview.md)
- 尝试 [SPARQL 查询库](sparql/overview.md)
- 查看 [度量报告](../data/processed/metrics_report.md)