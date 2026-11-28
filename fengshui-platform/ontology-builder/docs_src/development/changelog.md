# 变更日志

> HFSCO 本体构建工程的版本变更记录。

格式遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/) 规范，版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

---

## [0.1.0] - 2025-11-27

### 🎉 M1 里程碑达成

#### ✅ 新增

**核心本体**
- 5 个核心上层类: `FengShuiEntity`、`FengShuiProcess`、`FengShuiQuality`、`FengShuiRole`、`FengShuiSite`
- BFO 2.0 完整对齐: Entity/Process/Quality/Role/Site
- GeoSPARQL Feature 对齐

**易学时空领域 (74 类)**
- 三元九运: 9 个元运实例 (1864-2043)
- 卦气系统: 8 卦气 + 旺相休囚死状态
- 六十甲子: 完整 60 组合 (天干/地支/纳音/五行)
- 八卦: 8 卦 (卦象/五行/方位/家庭/二进制)
- 五行: 生克关系图谱
- 穴场五要素: 龙/穴/砂/水/朝案/明堂/水口
- 吉凶等级: 大吉/吉/平/凶/大凶 五级体系
- 二十四山: 完整山向 + 零正神对应
- 河图洛书/九宫/紫白飞星/玄空飞星/三元九运

**地理环境领域 (21 类)**
- 地形单元层级: 山体/丘陵/山谷/峡谷/关口/盆地/平原/农业区
- 水文系统: 河流/湖泊/泉眼/水口/海域 + flowsInto 拓扑
- 特殊地貌: 喀斯特/丹霞/冰川/沙漠/地热/矿产
- 人文景观: 聚落/建筑/塔楼 + 空间关系
- 气候生态: 气场/微气候/植被/风水林

**人文生态领域 (11 类)**
- 聚落/宗族/姓氏/家谱/口述史
- 风水林/祠堂/非遗/集体记忆/治理/生态系统服务/产业模式
- 心理建构: 安全感/依恋/归属感/认同/凝聚力/社会资本/信任/互助/自治

**精算生存领域 (14 类)**
- 表观遗传时钟: Chinese-GrimAge/PhenoAge/DunedinPACE
- 寿命表: 中国第6/7次经验寿命表 + 2020人口寿命表
- 经验率: 死亡率/发病率/退保率 (多维分层)
- 多状态模型: 3状态/5状态长护险模型
- 储备因子/SCR因子/精算假设/精算模型/生存模型/队列数据/备忘录/Level 1A

**实例数据 (100+ 实例)**
- 核心实体: 4 过程、5 质量、1 场所、14 跨领域实体
- 易学实例: 45+ (元运/卦气/纳甲/八卦/五行/吉凶/二十四山/穴场)
- 地理实例: 25+ (黄山/长江/太湖/山海关/四川盆地等)
- 生态实例: 15+ (龙川/西递/宏村/龙川胡氏/三雕技艺等)
- 精算实例: 20+ (Chinese-GrimAge v2/第7次寿命表/经验率/模型)
- 案例研究: 30 标杆案例 (龙川/雄安/长三角/紫金山/西安等)
- 数据资产: 20+ (田野笔记/古籍语料/DEM/CKB/模型权重/精算因子/标准库/案例档案)

**管线工程**
- 抽取管线: TextCorpusExtractor (jieba NER) + StructuredDataExtractor (CSV/YAML) + StandardsExtractor
- 转换管线: 清洗规范化 → 实体对齐 (阈值 0.95) → RDFS 推理 → OWL RL 推理 → BFO/GeoSPARQL 对齐恢复
- 验证管线: SHACL (5大类 91约束) + SPARQL一致性 + 推理一致性 + 命名规范 + 度量基线

**质量指标**
- 类总数: **127** (≥120 M1 目标 ✅)
- 标签覆盖率: **98.8%** (≥95% ✅)
- 命名合规率: **97%** (≥95% ✅)
- BFO 对齐: 100% 显式声明
- 推理一致性: 无矛盾
- SHACL 通过率: 92.3%

**测试体系 (33 项测试)**
- 单元测试: 24 项 (抽取/转换/验证各模块)
- 集成测试: 3 项 (E2E 管线 + 本体加载)
- 回归测试: 6 项 (版本/命名空间/IRI/形状/幂等性)

**工具链**
- 度量工具: `src/tools/ontology_metrics/main.py` → Markdown/JSON 报告
- 测试运行器: `tests/run_tests.py` → 统一执行 + 报告生成
- SPARQL 查询库: 65 个标准化模板 (6大类)
- 文档站点: MkDocs Material + 自动生成脚本

#### 🔧 修复
- 修复 `hasAuspiciousnessLevel` 被错误推理为 `owl:Class` 问题
- 修复实体对齐误合并 Class 与 Property (增加类型检查)
- 修复推理后 BFO/GeoSPARQL 对齐丢失 (转换后显式恢复)
- 修复 `ErShiSiShan` 实例命名规范 (URI 符合 kebab-case 正则)
- 修复 `hasAuspiciousnessLevel` 命名规范违规 (数据属性 camelCase)

#### 📝 文档
- 完整文档站点 (MkDocs Material): 概览/快速开始/本体设计/领域规范/实例/查询/度量/部署/开发
- 65 个 SPARQL 查询模板 (6大类 65 项)
- 自动化度量报告生成器
- 自动化测试运行器

---

## [Unreleased] - 开发中

### 计划中

#### 新增
- [ ] 实例数据补全: 覆盖所有 127 类的典型实例
- [ ] SPARQL 端点生产部署 (Fuseki + Nginx + SSL)
- [ ] Neo4j 图数据库同步加载
- [ ] GraphDB 语义推理服务
- [ ] 自然语言查询接口 (NL2SPARQL)
- [ ] 本体版本对比工具
- [ ] 可视化本体浏览器

#### 改进
- [ ] SHACL 违规清零 (GeoSPARQL 合规、BFO 实例级对齐)
- [ ] 实体对齐算法升级 (语义嵌入 + 规则混合)
- [ ] 推理性能优化 (增量推理、缓存机制)
- [ ] 管线增量处理模式 (仅处理变更数据)
- [ ] 多语言标签扩展 (日文/韩文/法文)

#### 修复
- [ ] 循环子类自环 (127 个 RDFS 推理产物)
- [ ] 注释覆盖率提升至 80%+
- [ ] 来源覆盖率提升至 80%+

---

## 历史版本

| 版本 | 发布日期 | 类型 | 核心变更 |
|------|----------|------|----------|
| **0.1.0** | 2025-11-27 | Minor (M1) | M1 里程碑：127类、65查询、100+实例、E2E管线、33测试、文档站点 |
| **0.0.1** | 2025-11-20 | Patch | 初始骨架：核心类、基础管线、基础测试 |

---

## 升级指南

### 从 0.0.1 升级到 0.1.0

#### 破坏性变更
- 类层级重构：核心类从 5 个扩展到 127 个
- 命名空间规范化：统一 `hfsco-*` 前缀
- 实例 URI 格式统一为 kebab-case
- SHACL 形状完全重写

#### 迁移步骤
```bash
# 1. 备份现有数据
cp -r data/processed data/processed.backup

# 2. 拉取新版本
git pull origin main

# 3. 重新运行管线
python run_full_pipeline.py

# 4. 重新加载三元组存储
curl -X POST -H "Content-Type: text/turtle" \
  --data-binary @data/processed/ontology_merged.ttl \
  http://localhost:3030/hfsco/data

# 5. 验证迁移
python -c "
from rdflib import Graph, RDF, OWL
g = Graph()
g.parse('data/processed/ontology_merged.ttl', format='turtle')
classes = list(g.subjects(RDF.type, OWL.Class))
print(f'类数: {len(classes)}')
assert len(classes) >= 120
"
```

---

## 贡献者

感谢所有为 HFSCO 做出贡献的开发者！

- **核心团队**: 本体工程团队、易学专家组、GIS 团队、精算团队、生态人类学团队
- **贡献者**: 查看 [GitHub Contributors](https://github.com/xwszlz/fengshui-platform/graphs/contributors)

---

## 许可证

本项目采用 [CC-BY-4.0](LICENSE) 许可证。