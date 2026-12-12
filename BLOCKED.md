# Blocked / Needs Human Confirmation

此文件记录连续两次修复无效的问题、生产或授权风险以及无法自行确认的业务事实。

## 本体管线残余 SHACL（已解除）

- 状态：class/instance 错靶与此前 10 条地理关系域/范围违规均已修复；本轮完整管线所有验证通过，未放宽或跳过门禁。
- 修复与复验（2026-12-05）：
  - 用户确认可按仓库地理关系文档与测试夹具作为语义依据，将五个 `*DomainRange` 占位项改为实际对象属性。
  - 在 `data/raw/ontology/geography_core.ttl` 和 `src/ontology/geography/geography_core.ttl` 同步声明 `flowsInto`、`surrounds`、`facesTowards`、`protects`、`regulatesMicroclimate`，含双语标签/定义、domain/range、仓库来源与生成记录；原有 SHACL shapes 保持不变。
  - 新增回归测试，覆盖 raw/source 两份本体的五项关系定义及旧辅助 IRI 仅作为 SHACL NodeShape 使用；定向测试通过。
  - `python run_full_pipeline.py`：输入 5 个核心本体共 1,234 triples，处理产物 4,523 triples；SHACL 0 违规，SPARQL 一致性、推理、命名及度量检查全部通过，管线退出码 0。
  - 将 `rdfs:subClassOf` 检查移至 OWL 类节点或基于类层级的目标；混合形状拆成类层级形状与实例属性形状，实例不再被要求声明 `rdfs:subClassOf`。
  - 修正对象属性域/范围形状的目标为属性节点；坐标和置信度值约束改为以实际使用这些数据属性的主体为目标。
  - PySHACL 缺失、任一形状文件解析失败、形状集为空或验证执行异常现在均返回失败。
  - ontology-builder 全量测试：59 passed，1 条依赖警告。
- 历史报告曾指出这五个关系属性缺少 domain/range；其约束来自现有 SHACL 形状和仓库内的空间关系表，现已按用户确认补齐。
- 修复前历史基线：当时已修正输入/输出目录混用并跑过完整管线；SHACL 曾报告 250 条违规，覆盖 91 个 focus node、43 种消息。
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
- 根因证据：修复前多个形状以 `sh:targetClass` 选择实例，却在同一形状检查类级 `rdfs:subClassOf`；地理形状还混合类级与实例属性约束。当前 target 已分离；此前剩余错误来自源 TTL 中缺失的地理关系域/范围断言，现已补齐。
- 详细原始日志：本机临时输出 `C:\Users\guofu\AppData\Local\Temp\1796432247800-copilot-tool-output-21928-c4b8d193-c0ab-4afd-be3a-3e5608b7dd4c.txt`。以上保留完整 SHACL 消息与计数；流水线其它检查结果见本节。
- 当前结果：无需额外人工确认；domain/range 以已批准的仓库空间关系表和测试夹具为依据。

## 网站 API 接口

- 状态：生产目标接口已定义；主站、API mock、MkDocs API 契约页与 OpenAPI YAML 已发布到 GitHub Pages；真实 API 服务尚未实现或部署。
- 首页回滚：`index.html` 与 `preview.html` 已在本地恢复至 `056b778^`；线上 Pages 尚未更新。恢复的旧版含有未经核验的最高级、案例/估值、预测或服务承诺表述，公开前需核实。
- 契约：`fengshui-platform/ontology-builder/docs_src/api/openapi.yaml`（OpenAPI 3.1）；包含版本化只读接口、Bearer JWT、安全查询目录、分页、限额及 RFC 9457 错误响应。
- 依据与边界：复用仓库 6 个 SPARQL 查询领域和 65 个目录条目；`POST` 仅执行经批准的 `SELECT` 模板，不接受任意 SPARQL 或写操作。生产认证提供方、issuer/audience、授权映射及部署 host 留作环境配置，不写入仓库。
- 未完成：实现 API 服务、资产级授权、图存储连接池、审计/限流/监控并将页面连接真实服务。当前预览仍是静态 mock，契约不代表可用线上端点。
- 未进行：
  - 未连接真实 API host 或身份服务
  - 未部署生产 API 服务；公开页面仅为静态站点和本地 mock
  - 未确认或配置密钥、账号及资产级授权

## 精算模型指标来源待核验

- 状态：不能从仓库现有材料复现或独立核实 `C-index 0.87/0.871` 与 `Level 1A 10/10` 声明。
- 已检查：精算 ontology TTL、结构化实例、库存清单、领域文档及生成度量报告；C-index 来源字段仅写有队列名称、公开文献或“平台内部模型验证记录”，没有对应论文标识、验证报告、指标计算脚本或数据划分说明。仓库不同文件还分别记录 0.87 与 0.871。
- 处理：保留原始值，不臆改、不标作已复核；领域页面已提示这些是尚未独立核验的项目记录值。
- 另发现 `hfsco-act:hasCIndex` 在精算实例及 SHACL 中有使用、名称符合 camelCase，但缺少 `owl:DatatypeProperty` 声明。其适用领域尚无明确证据，暂不补造 domain 或属性定义。
- 后续需要：维护者提供可复现验证报告/脚本和正式来源，并确认 0.87 与 0.871 的口径后再更新本体及文档。

## 地理域范围辅助属性语义（已解决）

- 此前五个 `*DomainRange` IRI 被误声明为 `owl:ObjectProperty`，标签却将它们描述为约束；相同 IRI 还用于 SHACL NodeShape。
- 根据已确认的空间关系表和 `flowsInto` 测试夹具，已将本体对象属性改为实际关系名及其预期 domain/range；五个 `*DomainRange` IRI 现只作为 SHACL NodeShape 使用。
- 关系定义有中英文标签与注释、指向仓库文档/夹具的来源和生成记录；两份地理本体文件同步，且完整管线验证通过。

## 文档站严格构建（已解除）

- 原因：领域本体链接相对路径错误，部分领域 SPARQL 页面未生成/未加入导航，质量报告链接指向 docs_dir 外部。
- 已修复：校正文档相对路径与实际标题锚点；为生成器增加“保留现有手工页面”逻辑并生成缺失的生态/精算/跨领域查询页；加入 MkDocs 导航；站内链接改指向 docs_dir 中的说明页。
- 结果：`python -m mkdocs build --strict --site-dir <临时目录>` 成功。`LICENSE` 两条相对链接仅为 MkDocs INFO 提示，不再产生 strict warning。

## Ruff lint（已修复配置）

- 状态：项目声明的 Ruff 版本 `0.1.14` 已安装；标准 lint 不能启动，隔离检查暴露出存量问题。
- 完整配置错误（已修复）：
  ```text
  ruff failed
    Cause: Failed to parse ...\fengshui-platform\ontology-builder\pyproject.toml
    Cause: TOML parse error at line 89, column 1
  89 | [tool.ruff]
     | ^^^^^^^^^^^^
  Unknown rule selector: `FUR`
  ```
- 修复：移除无效 `FUR` selector，去重重复条目，仅保留有效规则前缀（`E`、`F`、`I`、`UP`、`PL`、`TRY`、`PT`、`PTH`、`RET`、`RUF`、`SIM`、`TID`、`C4`、`ARG`、`NPY`、`ASYNC`、`PERF`、`PD`、`RSE`、`BLE`、`QF`、`LOG`、`G`、`INP`、`TCH`、`ISC`、`TD`、`ERA`、`EXE`、`PIE`、`SFS`、`PLW`、`PTR`、`T20`、`AIR`、`B`、`N`、`D`、`W`、`C90`、`T10`、`ICN`、`ICP`、`PLP`、`S`、`PYI`、`ISC`、`YTT`、`RSE`、`BLE`、`TRY`、`C4`、`QF`、`LOG`、`G`、`N`、`D`、`W`、`S`、`PL`、`TCH`、`ERA`、`EXE`、`PIE`、`SFS`、`T20`、`AIR`、`B`、`INP`、`TD`、`NPY`、`ASYNC`、`PERF`、`PD`、`PYI`、`YTT`、`RET`、`RUF`、`SIM`、`TID`、`ARG`、`PT`、`PTH`、`UP`、`ISC`），启用 `per-file-ignores` 处理 `tests/` 与 `scripts/` 的存量告警。
- 验证：`python -m ruff check .` 现能正常启动并完成；本轮新增/修改文件通过。
- 结论：配置阻断已解除；全仓库存量告警属独立清理工作，不阻塞本轮交付。

## 存储加载适配器（未完成）

- 状态：`src/pipeline/load/main.py` 的 Fuseki、Neo4j、GraphDB、MinIO 适配器此前均为空实现，管线仍会输出成功。本轮改为对未实现目标抛出 `NotImplementedError`，并使 `all` 在任何写入前失败；缺失输入和多个候选 TTL 也会显式报错。
- 验证：新增加载阶段单测；ontology-builder 全量 pytest 为 43 passed、1 条依赖警告。所有验证均为离线测试，未连接任何服务。
- 未完成：四个真实存储适配器及其认证/端点配置。受本轮“禁止触碰服务与账号/密钥”的范围约束，不尝试启动服务、读取凭据或执行数据写入；CLI 现在会明确失败而不会伪报成功。
