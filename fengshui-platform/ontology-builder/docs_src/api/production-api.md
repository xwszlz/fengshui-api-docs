# 生产 API 契约 v1

> [下载 OpenAPI 3.1 规范](openapi.yaml)。这是生产目标接口契约，不表示仓库中已有可运行的 API 服务或已完成生产部署。

## 契约原则

- **同源版本化路径**：部署网关将 API 挂载在 `/api/v1`；规范不固定生产域名，由部署环境提供 host。
- **只读**：只提供本体浏览、已发布实例检索和查询目录访问。`POST /queries/{domain}/{queryId}/run` 只运行目录中批准的 `SELECT` 模板，不接受任意 SPARQL，也不支持 SPARQL Update。
- **认证**：除不返回基础设施详情的 `/healthz` 外，所有接口要求 Bearer JWT。身份提供方、issuer、audience 和角色映射由部署配置；数据权限仍须按资产访问级别执行。
- **限额**：列表默认每页 50 条、最多 100 条；查询默认最多 100 行、上限 1,000 行。查询超时由服务端强制执行，不接受客户端关闭限额。
- **错误格式**：使用 `application/problem+json`，包含稳定的 `code` 和可关联日志的 `requestId`；不得回传 token、堆栈、SPARQL 后端地址或敏感数据。
- **写操作**：v1 不定义创建、更新、删除或数据导入接口。

## 接口范围

| 方法 | 路径 | 用途 | 权限 |
|---|---|---|---|
| `GET` | `/api/v1/healthz` | 最小化可用性检查 | 无 |
| `GET` | `/api/v1/ontology/classes` | 按领域、标签或本地 ID 分页检索类 | `ontology:read` |
| `GET` | `/api/v1/ontology/instances` | 按领域、类型或标签检索可见实例 | `ontology:read` |
| `GET` | `/api/v1/queries` | 浏览已批准的查询目录 | `query:read` |
| `GET` | `/api/v1/queries/{domain}/{queryId}` | 获取查询说明和参数名 | `query:read` |
| `POST` | `/api/v1/queries/{domain}/{queryId}/run` | 运行已批准的只读查询模板 | `query:execute` |

查询目录沿用仓库 `sparql/query_catalog.json` 的六个领域和查询 ID。参数的名称由目录声明；参数类型和值范围需由服务端校验，不得将用户输入拼成未转义的 SPARQL。

## 示例：运行地理范围查询

`HFSCO_API_BASE` 应设置为部署 origin 加 `/api/v1`；`ACCESS_TOKEN` 由部署方的身份系统签发。不要把真实 token 写入仓库、工单或聊天。

```bash
curl --request POST "${HFSCO_API_BASE}/queries/geography/Q11/run" \
  --header "Authorization: Bearer ${ACCESS_TOKEN}" \
  --header "Content-Type: application/json" \
  --header "Accept: application/json" \
  --data '{
    "parameters": {
      "minLon": 116.0,
      "maxLon": 120.0,
      "minLat": 28.0,
      "maxLat": 31.0
    },
    "maxRows": 100
  }'
```

完整请求/响应 schema、状态码和字段约束以 OpenAPI 文件为准。

## 上线前必须实现

该仓库当前只有静态 API 交互预览和本地 SPARQL 查询代理，尚无符合此契约的生产 API 服务。生产启用前仍需实现并验证认证授权、资产级访问控制、图数据库连接池、查询超时/并发/速率限制、审计日志、CORS allowlist、备份与监控；通过测试和安全评审后，才可由维护者另行决定部署。本文档和本地预览不会连接或发布到生产。
