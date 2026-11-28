# HFSCO 部署选项（已核查修正版）

> 核查时间：2026-11-28 11:16–11:25
> 核查方式：逐项读取本机文件系统、Docker Compose config 校验、Git 状态检查
> 修正对象：一份由 `docs_src/deployment/` 文档模板生成的部署总结。该总结把**模板示例**误写成了**已存在的配置**。
> 本文档只修正事实与命令，不启动任何服务、不改动现有配置。

---

## 0. 核查结论速览

| 原方案说法 | 实测结果 | 处理 |
|---|---|---|
| `site/` 静态站已构建 | ✅ 属实：75 个文件，`index.html` 56,669 B，构建时间 10:22:50（晚于 `mkdocs.yml` 10:22:39） | 保留 |
| 7 个服务与端口表 | ✅ 属实：与编排文件完全一致 | 保留 |
| Fuseki 数据集 `hfsco` | ✅ 属实：`fuseki-config/config.ttl` 中 `fuseki:name "hfsco"` | 保留 |
| 根目录有 `docker-compose.yml` | ❌ 实际在 `deployment/docker/docker-compose.yml` | **已修正路径与命令** |
| `.github/workflows/ci.yml` 已配置 | ❌ 项目内无 `.github/` 目录；`docs_src/deployment/ci-cd.md` 里是**模板**，不是已落地的 workflow | **已改写为"现状 + 落地步骤"** |
| `cp .env.example .env` | ❌ 无 `.env.example`；实际 compose 为 3 处硬编码密码字段，无 `${VAR}` 引用 | **已删除该步骤** |
| `Dockerfile.docs` / `nginx.conf` 存在 | ❌ 不存在；原文档给的是待创建的内联模板 | **已标注为"需先创建"** |

---

## 1. 文档站部署（MkDocs）

### 1.1 当前状态

```text
site/                    已构建，75 个文件（含 404.html / sitemap / search_index）
mkdocs.yml               2026-11-28 10:22:39
site/index.html          2026-11-28 10:22:50   ← 晚于配置，构建产物是最新的
```

### 1.2 可选项

| 平台 | 命令 / 方式 | 现状适配 |
|---|---|---|
| **本地预览** | `mkdocs serve` | ✅ 立即可用 |
| **Netlify / Vercel** | 直接把 `site/` 目录拖进控制台，或连接仓库后指定发布目录 | ✅ 最省事，无仓库状态问题 |
| **Docker + Nginx** | 按 1.3 先创建 `Dockerfile.docs` 与 `nginx.conf` | ⚠️ 两个文件目前不存在 |
| **GitHub Pages** | `mkdocs gh-deploy --force` | ⚠️ 见下方警告 |
| Firebase / AWS S3+CloudFront | 按各平台上传 `site/` | ✅ 可行 |

### 1.3 GitHub Pages 的坑（原方案没提）

本项目的 Git 仓库根目录是 `E:/胡焱照`（**上两级**），不是 `ontology-builder/`：

```text
git 根        : E:/胡焱照
项目相对路径  : fengshui-platform/ontology-builder/
远程          : https://github.com/xwszlz/fengshui-api-docs.git
当前分支      : master          （无 gh-pages 分支）
工作区        : 78 处变更，其中 66 个未跟踪
```

在这个状态下直接 `mkdocs gh-deploy` 有两个风险：① 工作区不干净；② 仓库根是个人目录，gh-pages 分支可能混入其他内容。

**建议**：先用 Netlify / Vercel 拖 `site/` 验证效果；确要走 GitHub Pages，先把项目单独建成独立仓库或确认 gh-pages 分支内容可控。

### 1.4 若要用 Docker + Nginx（需先创建两个文件）

原方案给出的模板可用，但**文件目前不存在**，需先在 `ontology-builder/` 根目录创建：

```dockerfile
# Dockerfile.docs  —— 待创建
FROM nginx:alpine
COPY site/ /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
```

```nginx
# nginx.conf  —— 待创建
server {
    listen 80;
    server_name hfsco.yourdomain.com;
    root /usr/share/nginx/html;
    index index.html;
    location / { try_files $uri $uri/ /index.html; }
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
    add_header X-Frame-Options "SAMEORIGIN";
    add_header X-Content-Type-Options "nosniff";
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml;
}
```

```bash
docker build -f Dockerfile.docs -t hfsco-docs .
docker run -d -p 8080:80 --name hfsco-docs hfsco-docs
```

---

## 2. 全栈部署（修正路径）

### 2.1 正确命令

编排文件实际位置：`deployment/docker/docker-compose.yml`（不是项目根目录）。

```bash
# 方式 A：推荐，从项目根目录执行
docker compose -f deployment/docker/docker-compose.yml up -d

# 方式 B：切到编排目录再执行
cd deployment/docker
docker compose up -d
```

两种方式的 `config` 校验均通过（实测 EXIT=0）。旧式 `docker-compose` 命令本机也存在，但建议统一用 `docker compose`（v2）。

### 2.2 环境变量

原方案的 `cp .env.example .env` **无法执行**——该文件不存在。实测编排文件中没有 `${VAR}` 引用，密码是直接写在文件里的（Fuseki / PostgreSQL / MinIO 共 3 处）。

因此：
- 当前不需要 `.env` 即可启动
- 但**这本身就是安全风险**：生产环境应改为环境变量注入，并把 `deployment/docker/docker-compose.yml` 中的密码提取到未纳入版本控制的 `.env`

### 2.3 服务清单（实测核对无误）

| 服务 | 端口 | 用途 |
|---|---|---|
| Fuseki | 3030 | SPARQL endpoint |
| Neo4j | 7474 / 7687 | 图数据库 |
| GraphDB | 7200 | 语义推理 |
| MinIO | 9000 / 9001 | 对象存储 |
| PostgreSQL | 5432 | 关系数据 |
| Redis | 6379 | 缓存 |
| Elasticsearch | 9200 / 9300 | 全文检索 |

### 2.4 加载本体并验证

```bash
docker compose -f deployment/docker/docker-compose.yml up -d

# 数据集名 hfsco 已核实（fuseki-config/config.ttl）
curl -X POST -H "Content-Type: text/turtle" \
  --data-binary @data/processed/ontology_merged.ttl \
  http://localhost:3030/hfsco/data

curl "http://localhost:3030/hfsco/query?query=SELECT%20(COUNT(*)%20AS%20%3Fc)%20WHERE%20%7B%20%3Fs%20a%20owl%3AClass%20%7D"
```

`data/processed/ontology_merged.ttl` 实测存在，207,908 B。

---

## 3. CI/CD 现状（原方案虚构部分）

**当前事实：没有 CI/CD 流水线。**

- 项目内不存在 `.github/` 目录
- `docs_src/deployment/ci-cd.md` 是一份**流水线设计模板**（含 `name: CI/CD Pipeline` 的示例 YAML），尚未落地为 workflow 文件
- 原方案列出的 6 个 Secret（`DOCKER_PASSWORD` / `FUSEKI_ADMIN_PASSWORD` / `NEO4J_PASSWORD` / `POSTGRES_PASSWORD` / `MINIO_ROOT_PASSWORD` / `CODECOV_TOKEN`）目前**没有任何 workflow 消费**

若要落地，步骤是：

1. 在项目根创建 `.github/workflows/ci.yml`（可参考 `docs_src/deployment/ci-cd.md` 的模板）
2. 确认 Git 仓库归属——目前仓库根是 `E:/胡焱照`，CI 文件提交后会落到 `xwszlz/fengshui-api-docs` 仓库
3. 在该仓库 Settings → Secrets 中配置上述 6 项
4. 注意模板里的分支是 `main` / `develop`，而当前实际分支是 `master`，需对齐

---

## 4. 常用命令（修正版）

```bash
# 文档
mkdocs build --strict          # 构建到 site/
mkdocs serve                   # 本地预览
# mkdocs gh-deploy --force     # ⚠️ 见 1.3 的仓库状态警告

# 全栈（注意路径）
docker compose -f deployment/docker/docker-compose.yml up -d
docker compose -f deployment/docker/docker-compose.yml down
docker compose -f deployment/docker/docker-compose.yml ps

# 加载本体
curl -X POST -H "Content-Type: text/turtle" \
  --data-binary @data/processed/ontology_merged.ttl \
  http://localhost:3030/hfsco/data

# 流水线脚本与测试
python run_full_pipeline.py
pytest tests/ -v --tb=short
python src/tools/ontology_metrics/main.py \
  --input data/processed --output data/processed/metrics_report.md
```

上述脚本路径均实测存在：`run_full_pipeline.py`（2,858 B）、`src/tools/ontology_metrics/main.py`（15,159 B）、`tests/`（含 fixtures / integration / regression）。

---

## 5. 生产清单（按真实现状重标）

| 项目 | 现状 |
|---|---|
| SSL/TLS 证书 | ❌ 未配置 |
| DNS 指向 | ❌ 未配置 |
| 环境变量安全 | ❌ 密码硬编码在 compose 中，无 `.env` 机制 |
| 备份策略 | ❌ 未见定时任务（有数据卷目录，但无自动 dump） |
| 监控（Prometheus/Grafana） | ❌ 未见配置 |
| 日志聚合 | ❌ 未见配置 |
| SPARQL 限流 | ❌ 未见配置 |
| 服务鉴权 | ⚠️ 部分有（Fuseki/Neo4j/MinIO 密码字段），未逐项验证 |
| 安全更新计划 | ❌ 未见 |
| CI/CD | ❌ 未配置（模板在 `docs_src/deployment/ci-cd.md`） |

---

## 6. 结论

- **文档站**：`site/` 已是最新构建产物，可直接部署到 Netlify / Vercel；GitHub Pages 需先处理仓库状态。
- **全栈**：编排文件与 7 个服务齐备，命令路径需按本文档修正；启动前建议先把硬编码密码改成环境变量。
- **CI/CD 与安全项**：原方案描述的是**目标状态**，不是现状。需按第 3、5 节逐项补齐后才能称"production-ready"。
