# CI/CD 流水线

## GitHub Actions 工作流

### 1. 主流水线 (.github/workflows/ci.yml)

{% raw %}
```yaml
name: CI/CD Pipeline

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]
  schedule:
    - cron: '0 2 * * 0'  # 每周日 02:00 定时运行

env:
  PYTHON_VERSION: '3.11'
  DOCKER_REGISTRY: ghcr.io
  IMAGE_NAME: ${{ github.repository }}

jobs:
  # 1. 代码质量检查
  lint:
    name: 代码质量
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: 设置 Python
        uses: actions/setup-python@v5
        with:
          python-version: ${{ env.PYTHON_VERSION }}
          cache: 'pip'
      
      - name: 安装依赖
        run: |
          pip install -r requirements.txt
          pip install black ruff mypy
      
      - name: 代码格式检查
        run: |
          black --check .
          ruff check .
      
      - name: 类型检查
        run: mypy src/

  # 2. 单元测试
  test-unit:
    name: 单元测试
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: 设置 Python
        uses: actions/setup-python@v5
        with:
          python-version: ${{ env.PYTHON_VERSION }}
          cache: 'pip'
      
      - name: 安装依赖
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-cov pytest-mock
      
      - name: 运行单元测试
        run: pytest tests/unit/ -v --cov=src --cov-report=xml
      
      - name: 上传覆盖率
        uses: codecov/codecov-action@v4
        with:
          files: ./coverage.xml

  # 3. 回归测试
  test-regression:
    name: 回归测试
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: 设置 Python
        uses: actions/setup-python@v5
        with:
          python-version: ${{ env.PYTHON_VERSION }}
          cache: 'pip'
      
      - name: 安装依赖
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-cov pytest-mock
      
      - name: 运行回归测试
        run: pytest tests/regression/ -v

  # 4. 集成测试 (需 Docker)
  test-integration:
    name: 集成测试
    runs-on: ubuntu-latest
    services:
      fuseki:
        image: stain/jena-fuseki:4.10.0
        ports: ['3030:3030']
        options: --health-cmd="curl -f http://localhost:3030/\$/ping" --health-interval=10s --health-timeout=5s --health-retries=5
      neo4j:
        image: neo4j:5.15
        ports: ['7474:7474', '7687:7687']
        env:
          NEO4J_AUTH: neo4j/testpassword
        options: --health-cmd="cypher-shell -u neo4j -p testpassword 'RETURN 1'" --health-interval=10s --health-timeout=5s --health-retries=5
      postgres:
        image: postgres:16
        ports: ['5432:5432']
        env:
          POSTGRES_DB: hfsco
          POSTGRES_USER: hfsco
          POSTGRES_PASSWORD: testpassword
        options: --health-cmd="pg_isready -U hfsco -d hfsco" --health-interval=10s --health-timeout=5s --health-retries=5
    steps:
      - uses: actions/checkout@v4
      
      - name: 设置 Python
        uses: actions/setup-python@v5
        with:
          python-version: ${{ env.PYTHON_VERSION }}
          cache: 'pip'
      
      - name: 安装依赖
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-cov pytest-mock
      
      - name: 等待服务就绪
        run: |
          sleep 30
          curl -f http://localhost:3030/\$/ping
      
      - name: 运行集成测试
        run: pytest tests/integration/ -v
        env:
          FUSEKI_URL: http://localhost:3030/hfsco
          NEO4J_URI: bolt://localhost:7687
          NEO4J_USER: neo4j
          NEO4J_PASSWORD: testpassword

  # 5. 完整管线验证
  pipeline:
    name: 完整管线
    runs-on: ubuntu-latest
    needs: [lint, test-unit, test-regression]
    steps:
      - uses: actions/checkout@v4
      
      - name: 设置 Python
        uses: actions/setup-python@v5
        with:
          python-version: ${{ env.PYTHON_VERSION }}
          cache: 'pip'
      
      - name: 安装依赖
        run: |
          pip install -r requirements.txt
      
      - name: 运行完整管线
        run: python run_full_pipeline.py
        timeout-minutes: 30
      
      - name: 验证输出
        run: |
          python -c "
          from rdflib import Graph
          g = Graph()
          g.parse('data/processed/ontology_merged.ttl', format='turtle')
          from rdflib import RDF, OWL
          classes = list(g.subjects(RDF.type, OWL.Class))
          assert len(classes) >= 120, f'类数不足: {len(classes)}'
          print(f'类数: {len(classes)} ✅')
          "

  # 6. 文档构建
  docs:
    name: 文档构建
    runs-on: ubuntu-latest
    needs: [lint]
    steps:
      - uses: actions/checkout@v4
      
      - name: 设置 Python
        uses: actions/setup-python@v5
        with:
          python-version: ${{ env.PYTHON_VERSION }}
          cache: 'pip'
      
      - name: 安装文档工具
        run: |
          pip install mkdocs-material mkdocs-macros-plugin mkdocs-gen-files mkdocs-literate-nav
      
      - name: 构建文档
        run: mkdocs build --strict
      
      - name: 上传文档构件
        uses: actions/upload-artifact@v4
        with:
          name: docs
          path: site/
          retention-days: 30

  # 7. Docker 镜像构建
  docker:
    name: Docker 构建
    runs-on: ubuntu-latest
    needs: [test-unit, test-regression]
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    steps:
      - uses: actions/checkout@v4
      
      - name: 设置 Docker Buildx
        uses: docker/setup-buildx-action@v3
      
      - name: 登录容器注册表
        uses: docker/login-action@v3
        with:
          registry: ${{ env.DOCKER_REGISTRY }}
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      
      - name: 构建并推送镜像
        uses: docker/build-push-action@v5
        with:
          context: .
          push: true
          tags: |
            ${{ env.DOCKER_REGISTRY }}/${{ env.IMAGE_NAME }}:latest
            ${{ env.DOCKER_REGISTRY }}/${{ env.IMAGE_NAME }}:${{ github.sha }}
          cache-from: type=gha
          cache-to: type=gha,mode=max

  # 8. 部署到预发布环境
  deploy-staging:
    name: 部署预发布
    runs-on: ubuntu-latest
    needs: [pipeline, docs, docker]
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    environment: staging
    steps:
      - name: 部署到预发布
        run: |
          echo "🚀 部署到预发布环境..."
          # 这里添加实际部署命令
          echo "✅ 预发布部署完成"

  # 9. 发布发布版
  release:
    name: 发布版本
    runs-on: ubuntu-latest
    needs: [deploy-staging]
    if: github.event_name == 'push' && startsWith(github.ref, 'refs/tags/v')
    environment: production
    steps:
      - name: 创建发布
        uses: actions/create-release@v1
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        with:
          tag_name: ${{ github.ref }}
          release_name: Release ${{ github.ref }}
          body: |
            HFSCO 本体发布
            
            ## 变更内容
            - 本体类数量更新
            - SPARQL 查询库更新
            - 文档站点更新
            
            ## 安装
            ```bash
            docker pull ghcr.io/xwszlz/fengshui-ontology:latest
            ```
          draft: false
          prerelease: false

  # 10. 通知
  notify:
    name: 通知
    runs-on: ubuntu-latest
    needs: [pipeline, docs, docker, deploy-staging, release]
    if: always()
    steps:
      - name: 发送通知
        if: failure()
        run: |
          echo "❌ 流水线失败"
          # 这里添加钉钉/飞书/Slack 通知
          
      - name: 成功通知
        if: success()
        run: |
          echo "✅ 所有任务完成"
```
{% endraw %}

---

## 分支策略

```
main (保护分支)
  ├── develop (开发分支)
  │   ├── feature/xxx (功能分支)
  │   ├── fix/xxx (修复分支)
  │   └── docs/xxx (文档分支)
  ├── release/v0.x.0 (发布分支)
  └── hotfix/xxx (热修复分支)
```

### 分支保护规则

| 分支 | 要求审查 | 要求通过检查 | 要求线性历史 | 禁止强推 |
|------|----------|--------------|--------------|----------|
| main | ✅ 1人 | ✅ 所有检查 | ✅ | ✅ |
| develop | ✅ 1人 | ✅ 单元+回归 | ❌ | ✅ |
| release/* | ✅ 1人 | ✅ 所有检查 | ✅ | ✅ |

---

## 版本发布流程

```mermaid
graph LR
    A[开发完成] --> B[合并到 develop]
    B --> C[创建 release/v0.x.0 分支]
    C --> D[预发布测试]
    D --> E{测试通过?}
    E -->|否| F[修复 Bug]
    F --> C
    E -->|是| G[合并到 main]
    G --> H[打 Tag v0.x.0]
    H --> I[GitHub Release]
    I --> J[Docker 镜像构建]
    J --> K[部署生产环境]
    K --> L[通知团队]
```

---

## 环境变量矩阵

| 环境 | FUSEKI_URL | NEO4J_URI | POSTGRES_URL | 用途 |
|------|------------|-----------|--------------|------|
| 本地开发 | http://localhost:3030 | bolt://localhost:7687 | localhost:5432 | 本地开发测试 |
| CI 测试 | http://localhost:3030 | bolt://localhost:7687 | localhost:5432 | CI 集成测试 |
| 预发布 | https://staging-fuseki.xxx | bolt://staging-neo4j:7687 | staging-db:5432 | 预发布验证 |
| 生产 | https://fuseki.huyanzhao.org | bolt://prod-neo4j:7687 | prod-db:5432 | 生产服务 |

---

## 密钥管理

| 密钥 | 存储位置 | 轮换周期 | 访问权限 |
|------|----------|----------|----------|
| `GITHUB_TOKEN` | GitHub Secrets | 自动 | 仓库级 |
| `DOCKER_PASSWORD` | GitHub Secrets | 90天 | 仓库级 |
| `FUSEKI_ADMIN_PASSWORD` | GitHub Secrets / Vault | 90天 | 仅部署 |
| `NEO4J_PASSWORD` | GitHub Secrets / Vault | 90天 | 仅部署 |
| `POSTGRES_PASSWORD` | GitHub Secrets / Vault | 90天 | 仅部署 |
| `MINIO_ROOT_PASSWORD` | GitHub Secrets / Vault | 90天 | 仅部署 |
| `CODECOV_TOKEN` | GitHub Secrets | 永久 | 仓库级 |

---

## 性能基准

| 阶段 | 目标时间 | 当前基线 | 告警阈值 |
|------|----------|----------|----------|
| Lint + 类型检查 | < 3分钟 | 2分30秒 | > 5分钟 |
| 单元测试 | < 5分钟 | 4分钟 | > 10分钟 |
| 回归测试 | < 3分钟 | 2分钟 | > 5分钟 |
| 集成测试 | < 10分钟 | 8分钟 | > 15分钟 |
| 完整管线 | < 20分钟 | 15分钟 | > 30分钟 |
| 文档构建 | < 3分钟 | 2分钟 | > 5分钟 |
| Docker 构建 | < 10分钟 | 7分钟 | > 15分钟 |
| 总流水线 | < 45分钟 | 35分钟 | > 60分钟 |

---

## 故障排查

| 失败阶段 | 常见原因 | 排查步骤 |
|----------|----------|----------|
| Lint 失败 | 格式/类型错误 | 本地运行 `black . && ruff check . && mypy src/` |
| 单测失败 | 逻辑错误/依赖变更 | 本地复现 `pytest tests/unit/ -v` |
| 集成测试失败 | 服务未就绪/数据不匹配 | 检查服务健康、对比测试数据 |
| 管线失败 | 推理错误/SHACL 违规 | 查看管线日志、SHACL 报告 |
| Docker 构建失败 | 依赖缺失/架构不匹配 | 检查 Dockerfile、架构兼容性 |
| 部署失败 | 配置错误/服务未就绪 | 检查环境变量、服务健康检查 |