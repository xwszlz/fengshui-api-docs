# 本地开发环境搭建

## 环境要求

| 组件 | 版本要求 | 安装方式 |
|------|----------|----------|
| Python | 3.11+ | 官网下载 / pyenv |
| Docker | 20.10+ | Docker Desktop |
| Git | 2.30+ | 官网下载 |
| 内存 | 8GB+ | 建议 16GB+ |
| 磁盘 | 10GB+ | SSD 推荐 |

---

## 1. 克隆代码

```bash
git clone https://github.com/xwszlz/fengshui-api-docs.git
cd fengshui-api-docs/fengshui-platform/ontology-builder
```

## 2. 创建虚拟环境

```bash
# Linux/macOS
python -m venv .venv
source .venv/bin/activate

# Windows
python -m venv .venv
.venv\Scripts\activate
```

## 3. 安装 Python 依赖

```bash
pip install -r requirements.txt

# 安装文档工具 (可选)
pip install mkdocs-material mkdocs-macros-plugin mkdocs-gen-files mkdocs-literate-nav
```

## 4. 启动基础设施

```bash
# 从 ontology-builder 目录进入本地 Compose 文件所在目录
cd deployment/docker
docker compose up -d
cd ../..

# 验证服务
curl http://localhost:3030/$/ping    # Fuseki
curl http://localhost:7474          # Neo4j Browser
curl http://localhost:7200          # GraphDB Workbench
curl http://localhost:9000          # MinIO Console
```

### 服务端口映射

| 服务 | 端口 | 说明 |
|------|------|------|
| Fuseki | 3030 | SPARQL 端点 |
| Neo4j | 7474/7687 | 图数据库 |
| GraphDB | 7200 | 三元组存储 |
| MinIO | 9000/9001 | 对象存储 |
| PostgreSQL | 5432 | 关系数据库 |
| Redis | 6379 | 缓存 |
| Elasticsearch | 9200 | 全文检索 |

---

## 5. 运行本体构建管线

> 当前完整管线会因 SHACL 违规以退出码 1 结束；请查看[验证报告](../metrics/shacl-validation.md)，不要把其它检查通过误认为 SHACL 门禁通过。

```bash
# 完整管线 (抽取 → 转换 → 验证)
python run_full_pipeline.py

# 或分步运行
# 1. 抽取
python -m src.pipeline.extract.main \
  --config config/namespaces.yaml \
  --input data/raw \
  --output data/interim \
  --source-type all

# 2. 转换
python -m src.pipeline.transform.main \
  --config config/namespaces.yaml \
  --input data/interim \
  --output data/processed

# 3. 验证
python -m src.pipeline.validate.main \
  --config config/namespaces.yaml \
  --shapes config/shacl_shapes \
  --data data/processed
```

---

## 6. 存储加载状态

当前加载器会解析并确定性选择 Turtle 文件，但 Fuseki、Neo4j、GraphDB 和 MinIO 的存储适配器尚未实现；指定这些目标时会明确报错，且不会写入数据。不要把当前加载阶段视为可用的存储部署流程。

---

## 7. 运行测试

```bash
# 单元 + 回归测试
pytest tests/unit/ tests/regression/ -v

# 集成测试
pytest tests/integration/ -v

# 全部测试
pytest tests/ -v --tb=short
```

---

## 8. 生成文档站点

```bash
mkdocs serve
# 访问 http://localhost:8000
```

---

## 常用开发命令

```bash
# 运行单个测试
pytest tests/unit/test_extract.py::TestTextCorpusExtractor::test_extract_chinese_text -v

# 运行 SPARQL 查询
python sparql/run_query.py --query yijing:Q6 --format csv --output xuechang.csv

# 生成度量报告
python src/tools/ontology_metrics/main.py \
  --input data/processed \
  --output data/processed/metrics_report.md

# 重新生成类文档
python scripts/gen_class_docs.py

# 重新生成查询文档
python scripts/gen_query_docs.py

# 重新构建文档
mkdocs build
```

---

## 常见问题排查

| 问题 | 原因 | 解决方案 |
|------|------|----------|
| `ModuleNotFoundError: rdflib` | 依赖未安装 | `pip install -r requirements.txt` |
| Docker 启动失败 | 端口冲突 | 先检查端口占用进程；确认归属后再自行处理，不要停止未知进程 |
| 管线报错 `MemoryError` | 内存不足 | 增加 Docker 内存限制或减少 jieba 缓存 |
| SPARQL 端点连接失败 | Fuseki 未启动 | `docker ps | grep fuseki` 检查容器状态 |
| 测试失败 `MemoryError` | 测试并发内存不足 | 单独运行: `pytest tests/unit/test_extract.py -v` |
| 文档构建警告 | 缺失 nav 文件 | 创建对应 .md 文件或调整 nav |

---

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

---

## 调试技巧

```bash
# 查看管线日志
python run_full_pipeline.py 2>&1 | tee pipeline.log

# 查看 Fuseki 日志
docker logs fuseki

# 查看 Neo4j 日志
docker logs neo4j

# 进入容器调试
docker exec -it fuseki bash

# 查看三元组数量
curl "http://localhost:3030/hfsco/query?query=SELECT%20(COUNT(*)%20AS%20%3Fc)%20WHERE%20%7B%20%3Fs%20%3Fp%20%3Fo%20%7D"
```