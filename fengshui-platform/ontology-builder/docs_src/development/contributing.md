# 贡献指南

感谢您对 HFSCO 项目的关注！我们欢迎各种形式的贡献。

---

## 贡献方式

| 类型 | 说明 | 入口 |
|------|------|------|
| **代码贡献** | 管线优化、新抽取器、验证规则 | Pull Request |
| **本体扩展** | 新增类/属性/实例、修正错误 | 本体编辑 + PR |
| **查询模板** | 新增 SPARQL 查询、优化现有查询 | SPARQL 文件 + PR |
| **文档改进** | 修正错别字、补充示例、翻译 | Markdown 编辑 + PR |
| **测试用例** | 新增单元/集成/回归测试 | 测试文件 + PR |
| **Bug 报告** | 发现 Bug、性能问题、文档错误 | GitHub Issues |
| **功能建议** | 新功能需求、架构改进 | GitHub Discussions |

---

## 开发环境搭建

```bash
# 1. Fork 仓库
# 2. 克隆你的 Fork
git clone https://github.com/your-username/fengshui-platform.git
cd fengshui-platform/ontology-builder

# 3. 创建虚拟环境
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 4. 安装依赖
pip install -r requirements.txt
pip install -e .[dev]  # 安装开发依赖

# 5. 安装预提交钩子
pre-commit install

# 6. 运行测试验证环境
pytest tests/unit/ -v
```

---

## 分支命名规范

| 类型 | 格式 | 示例 |
|------|------|------|
| 功能开发 | `feature/简短描述` | `feature/add-xuechang-query` |
| Bug 修复 | `fix/简短描述` | `fix/auspiciousness-level-typing` |
| 文档更新 | `docs/简短描述` | `docs/update-yijing-overview` |
| 重构 | `refactor/简短描述` | `refactor/entity-alignment-threshold` |
| 性能优化 | `perf/简短描述` | `perf/optimize-reasoning-cache` |
| 测试 | `test/简短描述` | `test/add-xuechang-integration` |

---

## 提交规范

### Commit Message 格式

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Type 类型

| 类型 | 说明 | 示例 |
|------|------|------|
| `feat` | 新功能 | `feat(yijing): add xuechang auspiciousness query` |
| `fix` | Bug 修复 | `fix(transform): correct auspiciousness level typing` |
| `docs` | 文档更新 | `docs(yijing): update xuechang overview` |
| `refactor` | 重构 | `refactor(extract): optimize entity alignment threshold` |
| `perf` | 性能优化 | `perf(reasoning): cache rdfs inference results` |
| `test` | 测试相关 | `test(integration): add xuechang case test` |
| `chore` | 构建/工具/依赖更新 | `chore(deps): upgrade rdflib to 7.6.0` |
| `style` | 代码格式(不影响逻辑) | `style: apply black formatting` |
| `ci` | CI/CD 配置 | `ci: add integration test to workflow` |

### 示例

```
feat(yijing): add xuechang auspiciousness level query

- Add Q6 query for xuechang auspiciousness levels
- Include mountain/facing/period/coordinate/elevation
- Add SPARQL template with ORDER BY level

Closes #123
```

---

## Pull Request 流程

### 1. 创建 PR 前检查

```bash
# 1. 同步上游
git fetch upstream
git rebase upstream/main

# 2. 运行完整测试
pytest tests/ -v --tb=short

# 3. 运行完整管线
python run_full_pipeline.py

# 4. 代码格式
black .
ruff check .
mypy src/

# 5. 文档构建
mkdocs build
```

### 2. PR 模板

```markdown
## 变更类型
- [ ] 新功能
- [ ] Bug 修复
- [ ] 文档更新
- [ ] 重构/优化
- [ ] 测试补充
- [ ] 其他

## 变更描述
简要描述变更内容和动机。

## 相关 Issue
Closes #123

## 变更详情
- 具体变更点 1
- 具体变更点 2

## 测试情况
- [ ] 单元测试通过
- [ ] 回归测试通过
- [ ] 集成测试通过
- [ ] 完整管线通过
- [ ] 文档构建通过

## 截图/日志 (如适用)

## 检查清单
- [ ] 代码符合规范 (black/ruff/mypy)
- [ ] 添加/更新了测试
- [ ] 更新了相关文档
- [ ] 更新了变更日志
- [ ] 无破坏性变更 (或已标记 breaking change)
```

### 3. 审查标准

| 维度 | 标准 |
|------|------|
| **功能正确性** | 逻辑无误、边界情况处理、错误处理完善 |
| **代码质量** | 可读性、复用性、模块化、无冗余 |
| **测试覆盖** | 新增功能有测试、边界情况覆盖、回归测试通过 |
| **文档完整** | 代码注释、API 文档、用户文档同步更新 |
| **性能** | 无明显退化、关键路径优化 |
| **安全性** | 无注入风险、敏感数据保护、最小权限 |
| **兼容性** | 无破坏性变更、版本号正确递增 |

---

## 代码规范

### Python 代码风格

```bash
# 自动格式化
black .

# 静态检查
ruff check .
mypy src/
```

### 关键规范

| 规范 | 要求 |
|------|------|
| 行长度 | ≤ 100 字符 |
| 缩进 | 4 空格 |
| 引号 | 双引号 |
| 类型注解 | 公共函数必须有类型注解 |
| 文档字符串 | Google 风格，公共类/函数必须有 |
| 导入顺序 | 标准库 → 第三方 → 本地，按字母序 |

### 示例

```python
def extract_entities(
    text: str,
    domain: str,
    threshold: float = 0.95
) -> List[Dict[str, Any]]:
    """从文本中抽取领域实体。
    
    Args:
        text: 输入文本
        domain: 领域标识 (yijing/geography/ecology/actuarial)
        threshold: 相似度阈值，默认 0.95
        
    Returns:
        实体列表，每个包含 id, keyword, domain, context
        
    Raises:
        ValueError: domain 不支持时抛出
    """
    if domain not in DOMAIN_KEYWORDS:
        raise ValueError(f"Unsupported domain: {domain}")
    
    # 实现逻辑...
    return entities
```

---

## 测试规范

### 测试命名

```python
# 文件名: test_<module>.py
# 类名: Test<ModuleName>
# 方法名: test_<feature>_<scenario>

class TestTextCorpusExtractor:
    def test_extract_chinese_text(self):
        """测试中文文本实体识别"""
        
    def test_extract_empty_file(self):
        """测试空文件处理"""
        
    def test_extract_invalid_domain(self):
        """测试无效领域抛出异常"""
```

### 测试分类

| 类型 | 目录 | 运行命令 | 覆盖目标 |
|------|------|----------|----------|
| 单元测试 | `tests/unit/` | `pytest tests/unit/` | 单个函数/类 |
| 集成测试 | `tests/integration/` | `pytest tests/integration/` | 端到端流程 |
| 回归测试 | `tests/regression/` | `pytest tests/regression/` | 版本稳定性 |

---

## 文档规范

### Markdown 规范

| 规范 | 要求 |
|------|------|
| 标题层级 | `#` 一级、`##` 二级、`###` 三级 |
| 代码块 | 必须指定语言 `python`、`sparql`、`bash` |
| 表格 | 必须有表头，对齐美观 |
| 链接 | 相对路径优先，外部链接新标签 |
| 图片 | 相对路径，提供 alt 文本 |

### 文档结构

```
# 一级标题 (页面标题)

## 二级标题 (章节)

### 三级标题 (小节)

正文内容...

```python
# 代码示例
def example():
    pass
```

| 表头1 | 表头2 |
|-------|-------|
| 内容1 | 内容2 |
```

---

## 行为准则

我们致力于营造开放、包容、尊重的社区环境。

### 期望行为

- 尊重不同观点和经验
- 接受建设性批评
- 关注问题而非人身攻击
- 对社区负责

### 不可接受行为

- 骚扰、歧视、侮辱
- 人身攻击、恶意评论
- 发布他人隐私信息
- 其他不职业行为

### 举报方式

如遇违规行为，请联系维护团队：`conduct@huyanzhao.org`

---

## 致谢

感谢所有为 HFSCO 做出贡献的开发者、专家、测试员和文档贡献者！

查看 [贡献者名单](https://github.com/xwszlz/fengshui-platform/graphs/contributors)。