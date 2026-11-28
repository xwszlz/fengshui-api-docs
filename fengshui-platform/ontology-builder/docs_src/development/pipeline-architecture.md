# 管线架构设计

## 整体架构

```
┌─────────────────────────────────────────────────────────────────┐
│                    HFSCO Ontology Pipeline                      │
├─────────────────────────────────────────────────────────────────┤
│  Extract (抽取)    │  Transform (转换)   │  Validate (验证)     │
├────────────────────┼─────────────────────┼──────────────────────┤
│ TextCorpusExtractor│ Clean & Normalize   │ SHACL Validation    │
│ StructuredExtractor│ Entity Alignment    │ SPARQL Consistency  │
│ StandardsExtractor │ RDFS + OWL RL       │ Naming Conventions  │
└────────────────────┴─────────────────────┴──────────────────────┘
```

---

## 核心模块

### 1. 抽取管线

```python
# src/pipeline/extract/main.py
class OntologyExtractor(ABC):
    """基础抽取器"""
    
class TextCorpusExtractor(OntologyExtractor):
    """文本语料抽取 - jieba NER + 关键词匹配"""
    
class StructuredDataExtractor(OntologyExtractor):
    """结构化数据抽取 - CSV/JSON/YAML 映射"""
    
class StandardsExtractor(OntologyExtractor):
    """标准规范抽取 - PDF/Word 解析 (占位)"""

def main():
    # 根据 --source-type 选择抽取器
    # 输出: data/interim/*.ttl
```

**输入源类型**:
- `text`: 纯文本语料 (.txt, .md)
- `structured`: 结构化数据 (.csv, .yaml, .json)
- `standards`: 标准文档 (.pdf, .docx, .xml)
- `all`: 全部

---

### 2. 转换管线

```python
# src/pipeline/transform/main.py
class OntologyTransformer:
    def transform(self, input_dir, output_dir):
        # 1. 加载并合并 TTL
        # 2. 清洗规范化
        # 3. 实体对齐 (模糊匹配阈值 0.95)
        # 4. RDFS 推理
        # 5. OWL RL 推理
        # 6. BFO/GeoSPARQL 对齐恢复
        # 7. 保存结果
```

**关键步骤**:

| 步骤 | 功能 | 关键参数 |
|------|------|----------|
| 加载合并 | 递归加载 .ttl 文件 | - |
| 清洗规范化 | 去重、补全标签、类型推断 | - |
| 实体对齐 | 模糊匹配相似实体 | 阈值 0.95 (SequenceMatcher) |
| RDFS 推理 | 子类/子属性/域范围传递 | DeductiveClosure(RDFS_Semantics) |
| OWL RL 推理 | 对称/传递/反射/逆/函数型 | DeductiveClosure(OWLRL_Semantics) |
| BFO 恢复 | 为实例添加显式 BFO 对齐 | 核心类 → BFO 映射表 |
| GeoSPARQL 恢复 | 为地理实例添加 Feature 声明 | 地理类 → Feature 映射表 |

---

### 3. 验证管线

```python
# src/pipeline/validate/main.py
class OntologyValidator:
    def validate(self, data_dir):
        checks = [
            ("SHACL 约束", self._validate_shacl),
            ("SPARQL 一致性", self._validate_sparql_consistency),
            ("推理一致性", self._validate_reasoning_consistency),
            ("命名规范", self._validate_naming_conventions),
            ("度量基线", self._validate_metrics_baseline),
        ]
        
        for name, check in checks:
            passed, msg = check(graph)
            if not passed:
                return False, f"{name}: {msg}"
        return True, "所有验证通过"
```

**验证项**:

| 验证类 | 检查项 | 失败处理 |
|--------|--------|----------|
| SHACL | 结构/命名/必需标注/域范围/BFO/GeoSPARQL | 记录违规详情 |
| SPARQL 一致性 | 孤立类/循环子类/域范围/标签/关键实例 | 记录违规详情 |
| 推理一致性 | OWL 矛盾检测 | 记录矛盾三元组 |
| 命名规范 | 类 PascalCase/属性 camelCase/实例 kebab-case | 记录违规列表 |
| 度量基线 | 类数/标签覆盖/实例数/属性覆盖 | 记录度量值 |

---

## 数据流向

```
data/raw/
├── text/           # 文本语料
├── structured/     # CSV/YAML/JSON
├── standards/      # 标准文档
└── ontology/       # 本体源文件 (5个核心 TTL)

        ↓ Extract
data/interim/
├── text_extracted.ttl
├── structured_extracted.ttl
└── standards_extracted.ttl

        ↓ Transform (合并 + 推理)
data/processed/
└── ontology_merged.ttl  ← 最终本体 (含推理闭包)

        ↓ Validate
验证报告 + 度量报告
```

---

## 配置驱动设计

### 命名空间配置

```yaml
# config/namespaces.yaml
prefixes:
  hfsco: "http://huyanzhao.org/ontology/hfsco#"
  hfsco-yj: "http://huyanzhao.org/ontology/hfsco/yijing#"
  hfsco-geo: "http://huyanzhao.org/ontology/hfsco/geography#"
  hfsco-eco: "http://huyanzhao.org/ontology/hfsco/ecology#"
  hfsco-act: "http://huyanzhao.org/ontology/hfsco/actuarial#"
  hfsco-ext: "http://huyanzhao.org/ontology/hfsco/extension#"
  bfo: "http://purl.obolibrary.org/obo/bfo/2.0#"
  ...
```

### SHACL 形状目录

```
config/shacl_shapes/
├── core/core_shapes.ttl           # 核心约束 (28组)
├── yijing/yijing_shapes.ttl       # 易学时空 (15组)
├── geography/geo_shapes.ttl       # 地理环境 (18组)
├── ecology/eco_shapes.ttl         # 人文生态 (15组)
└── actuarial/act_shapes.ttl       # 精算生存 (15组)
```

---

## 关键设计决策

| 决策点 | 选择 | 理由 |
|--------|------|------|
| 推理引擎 | owlrl.DeductiveClosure | 纯 Python、无外部依赖、OWL RL 完整 |
| 实体对齐 | SequenceMatcher (阈值 0.95) | 无需训练数据、中文友好、可解释 |
| BFO 对齐 | 显式恢复而非推理依赖 | SHACL 验证需要显式三元组 |
| 实体对齐时机 | 推理后 | 避免推理放大对齐错误 |
| 验证时机 | 转换后 | 确保验证的是最终推理结果 |
| 配置外部化 | YAML + 目录结构 | 便于维护、版本控制、CI/CD |

---

## 性能特征

| 阶段 | 时间复杂度 | 典型耗时 (127类/4000三元组) | 内存 |
|------|------------|------------------------------|------|
| Extract | O(N) | 2-5 秒 | 50 MB |
| Transform (含推理) | O(N²) | 10-15 秒 | 200 MB |
| Validate (SHACL) | O(N²) | 20-30 秒 | 300 MB |
| 总计 | - | ~30 秒 | < 500 MB |

---

## 扩展点

| 扩展点 | 接口 | 示例 |
|--------|------|------|
| 新抽取器 | 继承 `OntologyExtractor` | PDF 抽取器、API 抽取器 |
| 新验证器 | 继承 `OntologyValidator` | 自定义业务规则验证 |
| 新推理规则 | 扩展 `owlrl` 语义 | 自定义规则引擎 |
| 新导出格式 | 实现 `save()` 方法 | JSON-LD、RDF/XML、TriG |
| 新查询模板 | 添加 .sparql 文件 | 领域特定查询 |