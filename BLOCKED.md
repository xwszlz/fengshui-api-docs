# Blocked / Needs Human Confirmation

此文件记录连续两次修复无效的问题、生产或授权风险以及无法自行确认的业务事实。

## 本体管线残余 SHACL

- 状态：跳过到下一工作项，已由规则触发，未继续死等。
- 已尝试：
  - 使用显式未推理源图运行 SHACL
  - 修正循环子类查询，避免 OWL RL 自反三元组误判
  - 补齐实例坐标、海拔、吉凶等级、来源与版本
  - 修正对象属性注释和部分形状重复约束
  - 修正 Turtle 前缀与分号语法
- 剩余现象：
  - 纳甲实例如 `hfsco-yj:yi-chou` 缺少形状要求的 `hfsco:FengShuiProcess` 对齐
  - 卦气实例如 `hfsco-yj:gen-gua-qi`、`hfsco-yj:gua-qi-gen` 缺少形状要求的 `hfsco:FengShuiQuality` 对齐
- 完整报错来源：最近一次完整管线日志保存于临时工具输出，未写入仓库。
- 下一人工确认：
  - 决定是否为实例补显式继承关系，或收窄形状目标为类而非实例

## 网站 API 接口

- 状态：本地可预览，生产接口未接入。
- 原因：仓库没有后端 main.py 或 OpenAPI/Swagger 规范，只有静态 API 文档预览。
- 未进行：
  - 不连接真实域名
  - 不部署生产 API
  - 不确认密钥或账号

## 文档站严格构建

- 状态：普通构建已成功，`mkdocs build --strict` 仍因相对链接警告退出。
- 剩余警告：
  - 若干领域文档链接指向未生成的 `sparql/*.md`
  - 指向 `data/processed/metrics_report.md` 与 `test_report.md` 的文档路径未纳入 docs_dir
  - 少量目录相对链接需统一校正
