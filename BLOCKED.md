# Blocked / Needs Human Confirmation

此文件记录连续两次修复无效的问题、生产或授权风险以及无法自行确认的业务事实。

## 本体管线残余 SHACL

- 状态：class/instance 错靶已修正；最新完整管线仍有 10 条 SHACL 违规，属于 5 个地理关系的域/范围声明缺失。未通过降低严重级别、跳过约束或吞掉异常让门禁假通过。
- 本轮修正与复验（2026-12-05）：
  - 将 `rdfs:subClassOf` 检查移至 OWL 类节点或基于类层级的目标；混合形状拆成类层级形状与实例属性形状，实例不再被要求声明 `rdfs:subClassOf`。
  - 修正对象属性域/范围形状的目标为属性节点；坐标和置信度值约束改为以实际使用这些数据属性的主体为目标。
  - PySHACL 缺失、任一形状文件解析失败、形状集为空或验证执行异常现在均返回失败。
  - `python run_full_pipeline.py`：输入 5 个核心本体共 1,214 triples，处理产物 4,511 triples；SHACL 剩余 10 条违规，SPARQL 一致性、推理、命名及度量检查通过，管线退出码 1。
  - ontology-builder 全量测试：55 passed，1 条依赖警告。
  - 剩余报告全部来自这些关系属性的缺失域/范围：`flowsInto` 缺 `HydrologyFeature` 域和范围；`surrounds` 缺 `Landform` 域和范围；`facesTowards` 缺 `Landform` 域和范围；`protects` 缺 `FengShuiForest` 域及 `HumanLandscape` 范围；`regulatesMicroclimate` 缺 `FengShuiForest` 域及 `Microclimate` 范围。
  - 形状文件当前明确编码了这些期望，但 ontology TTL 未声明对应公理；结合下文的 `*DomainRange` 属性语义未决事项，不能无来源地补入或放宽这些关系约束。
- 修复前历史基线：本轮已修正输入/输出目录混用并跑过完整管线；SHACL 曾报告 250 条违规，覆盖 91 个 focus node、43 种消息。
- 已尝试：
  - 使用显式未推理源图运行 SHACL
  - 修正循环子类查询，避免 OWL RL 自反三元组误判
  - 补齐实例坐标、海拔、吉凶等级、来源与版本
  - 修正对象属性注释和部分形状重复约束
  - 修正 Turtle 前缀与分号语法
- 将完整管线的源图快照写入独立临时输入目录，避免递归读入 `data/processed` 的旧推理结果
  - 验证器固定优先读取 `ontology_merged.ttl`，并支持直接传入该文件
- 修复前完整运行记录（2026-12-05）：
  - 转换阶段仅加载 1 个源文件 `ontology_merged.ttl`，最终产物 4,517 triples；输入/输出隔离问题已排除。
  - SHACL 报告 250 条违规，覆盖 91 个不同 focus node、43 种消息；SPARQL 一致性、推理、命名及度量检查均通过，管线最终以退出码 1 结束。
  - 违规消息分布（数量 × 消息）：
    - 42 × 所有风水场所必须直接或间接是 `geosparql:Feature` 的子类
    - 42 × 所有风水场所必须直接或间接是 `bfo:Site` 的子类
    - 16 × 所有风水实体必须直接或间接是 `bfo:Entity` 的子类
    - 14 × 地形单元必须是 GeoSPARQL Feature 的子类
    - 14 × 所有地形单元必须是 `geosparql:Feature` 的子类
    - 13 × 河图洛书必须是风水实体的子类
    - 9 × 所有风水过程必须直接或间接是 `bfo:Process` 的子类
    - 7 × 水文要素必须是 GeoSPARQL Feature 的子类
    - 7 × 纳甲必须是风水过程的子类
    - 5 × 表观遗传时钟必须是风水实体的子类
    - 5 × 人文景观必须是 GeoSPARQL Feature 的子类
    - 5 × 聚落必须是风水实体的子类
    - 5 × 聚落必须对应地理人文景观
    - 5 × 人文景观必须是风水实体的子类
    - 4 × 二十四山必须是纳甲的子类
    - 4 × 生存模型必须是风水实体的子类
    - 3 × 穴场必须是地形单元的子类
    - 3 × 储备金因子必须是经验率的子类
    - 3 × 河流必须是水文要素的子类
    - 3 × 经验率必须是风水实体的子类
    - 3 × 水口必须是水文要素的子类
    - 3 × 族群必须是风水实体的子类
    - 3 × 山体必须是地形单元的子类
    - 3 × 姓氏必须是风水实体的子类
    - 2 × 朝案必须是地形单元的子类
    - 2 × 多状态模型必须是竞争风险模型的子类
    - 2 × Chinese-GrimAge 必须是表观遗传时钟的子类
    - 2 × 卦气必须是风水质量的子类
    - 2 × 明堂必须是地形单元的子类
    - 2 × 湖泊必须是水文要素的子类
    - 2 × 集体记忆必须是风水实体的子类
    - 2 × 竞争风险模型必须是生存模型的子类
    - 2 × 山口必须是地形单元的子类
    - 2 × 文化遗产必须是风水实体的子类
    - 1 × DunedinPACE 必须是表观遗传时钟的子类
    - 1 × 精算备忘录必须是风水实体的子类
    - 1 × 产业形态必须是风水实体的子类
    - 1 × 场所认同必须是心理安全感的子类
    - 1 × 水口必须对应易学水口概念
    - 1 × 社会治理必须是风水过程的子类
    - 1 × Level 1A 假设必须是风水过程的子类
    - 1 × 所有风水质量必须直接或间接是 `bfo:Quality` 的子类
    - 1 × PhenoAge 必须是表观遗传时钟的子类
- 根因证据：修复前多个形状以 `sh:targetClass` 选择实例，却在同一形状检查类级 `rdfs:subClassOf`；地理形状还混合类级与实例属性约束。当前 target 已分离；剩余错误是已启用的域/范围形状指向源 TTL 中缺失的断言。
- 详细原始日志：本机临时输出 `C:\Users\guofu\AppData\Local\Temp\1796432247800-copilot-tool-output-21928-c4b8d193-c0ab-4afd-be3a-3e5608b7dd4c.txt`。以上保留完整 SHACL 消息与计数；流水线其它检查结果见本节。
- 下一人工确认：
  - 确认上列 5 个地理关系的正式 domain/range 是否与当前 SHACL 期望一致，以及本体中 5 个 `*DomainRange` 对象属性的正式含义；确认后才能补写 TTL 公理或按批准语义调整形状。

## 网站 API 接口

- 状态：本地可预览，生产接口未接入。
- 原因：仓库没有生产后端实现或 OpenAPI/Swagger 契约，只有明确标注为模拟数据的静态 API 文档预览；自行生成规范会臆造生产路由和请求/响应结构。
- 未进行：
  - 不连接真实域名
  - 不部署生产 API
  - 不确认密钥或账号

## 精算模型指标来源待核验

- 状态：不能从仓库现有材料复现或独立核实 `C-index 0.87/0.871` 与 `Level 1A 10/10` 声明。
- 已检查：精算 ontology TTL、结构化实例、库存清单、领域文档及生成度量报告；C-index 来源字段仅写有队列名称、公开文献或“平台内部模型验证记录”，没有对应论文标识、验证报告、指标计算脚本或数据划分说明。仓库不同文件还分别记录 0.87 与 0.871。
- 处理：保留原始值，不臆改、不标作已复核；领域页面已提示这些是尚未独立核验的项目记录值。
- 后续需要：维护者提供可复现验证报告/脚本和正式来源，并确认 0.87 与 0.871 的口径后再更新本体及文档。

## 地理域范围辅助属性语义待确认

- 状态：`geography_core.ttl` 中的 `FlowsIntoDomainRange`、`SurroundsDomainRange`、`FacesTowardsDomainRange`、`ProtectsDomainRange`、`RegulatesMicroclimateDomainRange` 被声明为 `owl:ObjectProperty`，但标签称其为“域范围约束”，并且没有注释。
- 原因：这些名称看起来像约束辅助项，而非实例关系；直接补写关系注释会固化未经确认的模型含义。
- 处理：不新增推测性注释；需维护者确认它们是合法对象属性，还是应迁移为 SHACL/文档约束。

## 文档站严格构建（已解除）

- 原因：领域本体链接相对路径错误，部分领域 SPARQL 页面未生成/未加入导航，质量报告链接指向 docs_dir 外部。
- 已修复：校正文档相对路径与实际标题锚点；为生成器增加“保留现有手工页面”逻辑并生成缺失的生态/精算/跨领域查询页；加入 MkDocs 导航；站内链接改指向 docs_dir 中的说明页。
- 结果：`python -m mkdocs build --strict --site-dir <临时目录>` 成功。`LICENSE` 两条相对链接仅为 MkDocs INFO 提示，不再产生 strict warning。

## Ruff lint（待处理）

- 状态：项目声明的 Ruff 版本 `0.1.14` 已安装；标准 lint 不能启动，隔离检查暴露出存量问题。
- 完整配置错误：
  ```text
  ruff failed
    Cause: Failed to parse ...\fengshui-platform\ontology-builder\pyproject.toml
    Cause: TOML parse error at line 89, column 1
  89 | [tool.ruff]
     | ^^^^^^^^^^^^
  Unknown rule selector: `FUR`
  ```
- 已尝试：
  - `python -m ruff check .`：被上述无效 selector 阻断。
  - `python -m ruff check --isolated --select E,F,I .`：绕过项目配置后报告 262 项存量 lint findings。
  - 对本轮管线与测试涉及的 Python 文件按 `E,F,I` 隔离检查：报告 49 项（导入顺序、重复/未使用导入、未使用变量、长行等）；未批量改写旧代码以免扩大任务范围。
  - 对修改过的 `scripts/gen_query_docs.py` 单独按 `E,F,I`、100 列检查，通过。
- 结论：修复 Ruff 配置 selector 并清理全仓库存量 lint 属独立清理工作；当前仅确认本轮文档生成器通过，不能将全仓库 lint 标记为通过。

## 存储加载适配器（未完成）

- 状态：`src/pipeline/load/main.py` 的 Fuseki、Neo4j、GraphDB、MinIO 适配器此前均为空实现，管线仍会输出成功。本轮改为对未实现目标抛出 `NotImplementedError`，并使 `all` 在任何写入前失败；缺失输入和多个候选 TTL 也会显式报错。
- 验证：新增加载阶段单测；ontology-builder 全量 pytest 为 43 passed、1 条依赖警告。所有验证均为离线测试，未连接任何服务。
- 未完成：四个真实存储适配器及其认证/端点配置。受本轮“禁止触碰服务与账号/密钥”的范围约束，不尝试启动服务、读取凭据或执行数据写入；CLI 现在会明确失败而不会伪报成功。
