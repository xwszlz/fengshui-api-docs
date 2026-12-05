# Autonomous Work Progress

## 目标

- 本体层：补齐 TTL、SHACL、实例与可复现验证
- 数据实例：修复结构化实例、来源和必需关系
- 后端/API：修复管线、查询端点、加载与构建入口
- 前端页面：完善静态网站页面、路由与接口配置
- 样式：完成响应式与本地可用体验
- 构建：通过测试、静态构建和本地预览
- 部署说明：保持本地/文档清单，不涉及生产发布

## 当前状态

- 工作区分支：xwszlz-continue-hu-yanzhao（切换至 work/overnight-20261205 未生效）
- 当前基线：ontology-builder 全量 pytest 52 项通过（1 条依赖警告）
- 已完成：
  - 管线硬编码路径移除
  - ontology-builder 全量 pytest 52 项通过（1 条依赖警告）
  - SHACL 图改为显式源图+结构化实例
  - 修复循环子类误判
  - 修复易学、精算、生态实例与部分形状约束
  - 隔离完整管线源输入与 processed 输出，验证器固定选取本轮合并产物
  - 修正文档站相对链接与标题锚点，补充生态/精算/跨领域 SPARQL 文档及导航；MkDocs 严格构建通过
  - 增加本地静态 API 工作台预览，提供示例端点、响应面板、筛选与本地模拟
  - 加载阶段改为确定性选择合并 TTL；缺失/歧义输入及未实现存储目标均明确报错，不再假报成功
  - 修复 SPARQL 查询章节提取与前缀加载、目录参数替换、Q11 经纬度范围过滤、CSV/TSV 返回和导出；健康检查只处理 requests 异常
  - SPARQL 查询入口新增离线回归测试；ontology-builder 全量 pytest 52 项通过（1 条依赖警告）；未访问 SPARQL 端点
  - 校正 SHACL 报告中的实际违规数量与根因说明；修复本地开发指南的仓库/Compose 路径，并注明管线门禁和未实现存储适配器
  - 核对 3 个穴场实例的明堂/朝案/水口关系及目标类型均齐备；3 个结构化储备因子均有版本值（详见数据源范围说明）
  - 为 `partOf`、`hasChaoAn`、`hasMingTang` 补充源 TTL 注释；地理本体中 5 个 `*DomainRange` 声明仍待确认语义
- 当前阻塞：
  - 完整管线 SHACL 仍有 250 条违规，根因与 class/instance SHACL target 和层级路径语义有关，详情见 BLOCKED.md
  - 管线源/输出隔离及精确产物选择已修复；其余 SHACL 问题不通过放宽/跳过门禁处理

## 任务清单

### 本体层
- [ ] 清除剩余 SHACL 违规
- [x] 修复循环子类误判
- [ ] 补齐对象属性注释（已补 3 项；5 个地理 `*DomainRange` 声明待确认，见 BLOCKED.md）
- [ ] 统一实例属性命名

### 数据实例
- [x] 核对穴场明堂/朝案/水口关系（raw ontology 与 structured 输入共 3 个穴场，目标类型均存在）
- [x] 核对储备因子版本（structured 输入 3 个实例均有 hasFactorVersion）
- [ ] 核对精算模型指标来源

### 后端/API
- [x] 隔离完整管线源输入与 processed 输出，验证器固定选取本轮合并产物
- [ ] 修复 SHACL 违规并使完整管线退出码为 0（等待 SHACL 目标语义确认）
- [x] 移除实体加载的假成功行为；远端存储适配器仍未实现（见 BLOCKED.md）
- [x] 校验 SPARQL 查询入口（查询加载/参数/CSV/TSV/健康检查离线覆盖）

### 前端页面
- [x] 梳理 index.html 功能入口
- [x] 增加本地资源与 SPARQL 文档入口
- [x] 增加 API 静态工作台预览（示例端点、响应面板、筛选与本地模拟）
- [ ] 补齐生产 API 配置（需 OpenAPI 规范）
- [ ] 完成主要页面与路由收尾

### 样式
- [x] API 预览页响应式布局与窄屏溢出检查
- [x] 首页可访问性修复：主内容 landmark、跳过导航链接、可见焦点、移动端导航、提示词切换状态、减少动态效果、正文/金色文字对比度

### 构建测试
- [x] pytest 全量（ontology-builder 52 passed；1 条依赖警告）
- [x] 本体管线针对性回归（16 passed）
- [ ] SHACL/SPARQL pipeline（完整管线部分阻塞）
- [x] MkDocs build（非严格模式成功）
- [x] MkDocs strict build（通过；仅保留 LICENSE 相对路径信息提示）
- [x] 静态站本地预览（HTTP 200）
- [x] API 预览页 HTTP 200、脚本语法和示例交互检查
- [x] 首页浏览器检查（579px 视口无横向溢出；提示词切换状态与内容同步）
- [x] 首页内联脚本语法与正文/金色文字对比度检查（5.37:1 / 5.86:1）
- [ ] Ruff lint（阻塞：项目配置含无效 selector `FUR`；隔离检查发现存量告警，详见 BLOCKED.md）

## 最近续接

- 已提交：`79aaf61` API 静态工作台预览；`91e6d33` 管线源/输出隔离与验证器产物选择。
- 已提交：`fc87c8c` 文档严格构建修复。
- 已提交：`3b37dab` 加载阶段不再假报成功，并新增离线回归测试。
- 已提交：`e98d518` SPARQL 查询入口与模板修复；`4a5c7a1` SHACL/本地启动文档校正。
- 首页导航与可访问性问题已修复；Impeccable 检测器剩余两项为文案破折号频次及预览页字号比例提示，已核验为不改事实文案/现有层级的 advisory。
- SPARQL 查询运行器已修复查询块解析与前缀保留，地理 Q11 使用可替换经纬度边界，CLI/导出支持 CSV 和 TSV；65 个目录查询均可加载并通过语法解析，新增 9 项离线测试；全量 pytest 52 passed。未向默认 Fuseki 或其他端点发起请求。
- 文档修正：SHACL 页面现报告最新实测 250 条违规及 class/instance 目标混用根因；本地开发指南与当前仓库路径、Compose 位置、已知验证状态及未实现 loader 行为一致；MkDocs strict build 通过。
- 数据源审计：3 个穴场在本体/结构化源文件中均有明堂、朝案、水口关系及匹配类型，3 个结构化储备因子均有 `hasFactorVersion`；这些结构化实例不属于 `run_full_pipeline.py` 的 5 个核心 ontology 输入。精算 C-index 来源仍未核实，详情见 `BLOCKED.md`。
- 本体注释：已给 `partOf`、`hasChaoAn`、`hasMingTang` 增加可由逆属性/现有定义支持的注释；地理本体 5 个名为 `*DomainRange` 的 `owl:ObjectProperty` 声明看起来是约束辅助项，未臆造关系定义，留待维护者确认。
- 加载阶段只修复了输入与错误报告行为；未连接或写入任何存储服务。
- 当前分支仍为 `xwszlz-continue-hu-yanzhao`，不是用户期望的 `work/overnight-20261205`；分支切换未成功，未触碰 main。
- `.impeccable/hook.cache.json` 为本地未跟踪缓存，保留且不纳入提交。
