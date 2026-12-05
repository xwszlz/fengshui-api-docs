# Fuseki 配置指南

> ## ⚠️ P0 配置陷阱警告（2026-11-28 架构评审）
>
> **两个 `config.ttl` 不要改错：**
>
> | 文件 | 作用 | 是否生效 |
> |---|---|---|
> | `deployment/docker/fuseki-config/config.ttl` | **真正生效的配置**，compose 显式 `--config=/fuseki-config/config.ttl` | ✅ 改这里 |
> | `deployment/docker/fuseki-data/config.ttl` | 镜像自带的空 Server 示例，仅 1KB | ❌ 不要改 |
>
> **路径基准**：compose 在 `deployment/docker/`，其 `./fuseki-config` 挂载是相对 compose 文件解析的。
> 从项目根执行请用 `docker compose -f deployment/docker/docker-compose.yml ...`。
>
> **Jena 5.x 已移除 TDB1**：本文下方历史示例中的 `tdb:GraphTDB` / `tdb:unionDefaultGraph true`
> 已于 2026-11-28 修正为 `tdb2:DatasetTDB2`；如发现其他文档仍有 TDB1 写法，请勿照抄。
> 开启 `unionDefaultGraph true` 会让默认图变成只读并集，写入被静默丢弃。

## 目录结构

```
config/fuseki/
├── shiro.ini                 # 认证配置
├── fuseki.ttl                # 主配置
└── datasets/
    └── hfsco.ttl             # 数据集配置
```

---

## 核心配置文件

### 1. fuseki.ttl (主配置)

```turtle
@prefix :        <http://base/#> .
@prefix fuseki:  <http://jena.apache.org/fuseki#> .
@prefix rdf:     <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs:    <http://www.w3.org/2000/01/rdf-schema#> .
@prefix ja:      <http://jena.hpl.hp.com/2005/11/Assembler#> .
@prefix fuseki:  <http://jena.apache.org/fuseki#> .

# 服务器配置
:service_tdb_all  a                     fuseki:Service ;
    rdfs:label                "HFSCO TDB Dataset" ;
    fuseki:name               "hfsco" ;
    fuseki:serviceQuery       "query" ;
    fuseki:serviceQuery       "sparql" ;
    fuseki:serviceUpdate      "update" ;
    fuseki:serviceUpload      "upload" ;
    fuseki:dataset            :dataset_tdb ;
    fuseki:defaultGraph       <http://huyanzhao.org/ontology/hfsco#> .

# 数据集配置
:dataset_tdb a              ja:RDFDataset ;
    ja:defaultGraph       <#graph_tdb> ;
    rdfs:label            "HFSCO TDB Dataset" .

# TDB 图配置
<#graph_tdb> a              ja:Model ;
    ja:content            [ ja:externalContent <file:/fuseki/databases/hfsco> ] .
```

### 2. shiro.ini (认证配置)

```ini
[main]
# 密码哈希
sha256Matcher = org.apache.shiro.authc.credential.Sha256CredentialsMatcher
iniRealm.credentialsMatcher = $sha256Matcher

# 会话超时 (30分钟)
sessionManager = org.apache.shiro.web.session.mgt.DefaultWebSessionManager
sessionManager.globalSessionTimeout = 1800000
securityManager.sessionManager = $sessionManager

# 静态资源过滤
[urls]
/fuseki/** = authc
/$/ping = anon
/$/health = anon
/** = authc
```

### 3. datasets/hfsco.ttl (数据集配置)

```turtle
@prefix :        <http://base/#> .
@prefix fuseki:  <http://jena.apache.org/fuseki#> .
@prefix rdf:     <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs:    <http://www.w3.org/2000/01/rdf-schema#> .
@prefix ja:      <http://jena.hpl.hp.com/2005/11/Assembler#> .
@prefix tdb:     <http://jena.hpl.hp.com/2008/03/tdb#> .

:service_hfsco a                 fuseki:Service ;
    fuseki:name               "hfsco" ;
    fuseki:serviceQuery       "query" ;
    fuseki:serviceQuery       "sparql" ;
    fuseki:serviceUpdate      "update" ;
    fuseki:serviceUpload      "upload" ;
    fuseki:dataset            :dataset_hfsco ;
    fuseki:defaultGraph       <http://huyanzhao.org/ontology/hfsco#> .

:dataset_hfsco a               ja:RDFDataset ;
    ja:defaultGraph       <#graph_hfsco> ;
    rdfs:label            "HFSCO Ontology Dataset" .

<#graph_hfsco> a              tdb2:DatasetTDB2 ;
    tdb2:location         "/fuseki/databases/hfsco" .
```

---

## 启动参数优化

### JVM 参数

```bash
# Docker 环境变量
JVM_ARGS="-Xmx4g -Xms2g -XX:+UseG1GC -XX:MaxGCPauseMillis=200 -XX:+ParallelRefProcEnabled -XX:+UnlockExperimentalVMOptions -XX:+UseStringDeduplication"

# 或在 docker-compose.yml 中
environment:
  - JVM_ARGS=-Xmx4g -Xms2g -XX:+UseG1GC -XX:MaxGCPauseMillis=200
```

### Fuseki 服务器配置

```properties
# fuseki.properties
# 查询超时 (30秒)
queryTimeout=30000

# 更新超时 (60秒)
updateTimeout=60000

# 最大结果集 (10万行)
maxResults=100000

# 查询缓存大小
queryCacheSize=1000

# 并发连接数
jettyThreads=200

# 日志级别
logLevel=INFO
```

---

## 数据加载策略

### 批量加载 (推荐)

```bash
# 1. 停止 Fuseki
docker-compose stop fuseki

# 2. 使用 TDBLoader 批量加载 (更快)
docker run --rm -v $(pwd)/data/fuseki:/fuseki/databases \
  stain/jena-fuseki:4.10.0 \
  tdbloader --loc=/fuseki/databases/hfsco \
  /fuseki/databases/hfsco/ontology_merged.ttl

# 3. 重建索引
docker run --rm -v $(pwd)/data/fuseki:/fuseki/databases \
  stain/jena-fuseki:4.10.0 \
  tdbstats --loc=/fuseki/databases/hfsco

# 4. 启动 Fuseki
docker-compose up -d fuseki
```

### 增量加载 (运行时)

```bash
# SPARQL Update 加载
curl -X POST -H "Content-Type: application/sparql-update" \
  --data-binary @updates.sparql \
  http://localhost:3030/hfsco/update

# 或使用 HTTP PUT 加载文件
curl -X PUT -H "Content-Type: text/turtle" \
  --data-binary @new_data.ttl \
  http://localhost:3030/hfsco/data
```

---

## 性能调优

### TDB 配置优化

```turtle
# 在 fuseki.ttl 中添加
# TDB2 注意：Jena 5.x 已移除 TDB1，不要再使用 tdb:GraphTDB。
# 也不要开启 unionDefaultGraph true —— 默认图会变成只读的命名图并集，
# 写入默认图的数据会被静默丢弃。
<#graph_hfsco> a              tdb2:DatasetTDB2 ;
    tdb2:location         "/fuseki/databases/hfsco" .
```

### 查询优化建议

| 优化项 | 建议 |
|--------|------|
| 索引 | 确保 tdbstats 定期运行 |
| 查询超时 | 设置 30 秒超时防止阻塞 |
| 结果限制 | 默认 LIMIT 100000 |
| 并发控制 | 连接池 200，队列 1000 |
| 缓存 | 启用查询结果缓存 |

---

## 监控与维护

### 健康检查端点

```bash
# Ping 检查
curl http://localhost:3030/$/ping

# 数据集状态
curl "http://localhost:3030/hfsco/sparql?query=ASK%20%7B%20%3Fs%20%3Fp%20%3Fo%20%7D"

# 统计信息
curl "http://localhost:3030/hfsco/sparql?query=SELECT%20(COUNT(*)%20AS%20%3Fc)%20WHERE%20%7B%20%3Fs%20%3Fp%20%3Fo%20%7D"
```

### 日志分析

```bash
# 查看 Fuseki 日志
docker logs fuseki -f --tail 100

# 查询慢日志 (配置开启后)
grep "slow query" /var/log/fuseki/fuseki.log

# 错误统计
grep "ERROR" /var/log/fuseki/fuseki.log | wc -l
```

### 定期维护任务

```bash
#!/bin/bash
# weekly_maintenance.sh - 每周维护

# 1. 重建 TDB 统计信息
docker exec fuseki tdbstats --loc=/fuseki/databases/hfsco

# 2. 清理旧日志
find /var/log/fuseki -name "*.log" -mtime +30 -delete

# 3. 检查磁盘空间
df -h /fuseki/databases

# 4. 备份数据库
# (参考 backup.sh 脚本)

# 5. 检查查询性能
curl -X POST -H "Content-Type: application/sparql-query" \
  --data-binary @performance_test.sparql \
  http://localhost:3030/hfsco/sparql
```

---

## 故障排查

| 症状 | 可能原因 | 排查步骤 |
|------|----------|----------|
| 查询超时 | 复杂查询/无索引 | 检查查询计划、运行 tdbstats |
| 内存溢出 | 堆内存不足 | 增加 -Xmx，检查 GC 日志 |
| 加载失败 | 语法错误/内存不足 | 检查 TTL 语法、增加内存 |
| 查询结果为空 | 数据未加载/图错误 | 检查默认图、命名空间 |
| 更新失败 | 事务冲突/锁 | 检查并发、增加重试 |