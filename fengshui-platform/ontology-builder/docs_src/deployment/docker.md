# Docker 部署指南

## Docker Compose 服务编排

```yaml
# docker-compose.yml 核心服务
version: '3.8'

services:
  # 三元组存储 - Fuseki
  fuseki:
    image: stain/jena-fuseki:4.10.0
    ports:
      - "3030:3030"
    volumes:
      - ./data/fuseki:/fuseki/databases
      - ./config/fuseki:/fuseki/configuration
    environment:
      - ADMIN_PASSWORD=${FUSEKI_ADMIN_PASSWORD}
      - JVM_ARGS=-Xmx4g
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:3030/$/ping"]
      interval: 30s
      timeout: 10s
      retries: 3

  # 图数据库 - Neo4j
  neo4j:
    image: neo4j:5.15
    ports:
      - "7474:7474"
      - "7687:7687"
    volumes:
      - ./data/neo4j/data:/data
      - ./data/neo4j/logs:/logs
      - ./data/neo4j/import:/var/lib/neo4j/import
    environment:
      - NEO4J_AUTH=neo4j/${NEO4J_PASSWORD}
      - NEO4J_PLUGINS=["apoc", "graph-data-science"]
      - NEO4J_dbms_memory_heap_max__size=4G
    healthcheck:
      test: ["CMD", "cypher-shell", "-u", "neo4j", "-p", "${NEO4J_PASSWORD}", "RETURN 1"]
      interval: 30s
      timeout: 10s
      retries: 3

  # 三元组存储 - GraphDB
  graphdb:
    image: ontoforce/graphdb:10.6
    ports:
      - "7200:7200"
    volumes:
      - ./data/graphdb:/opt/graphdb/home
    environment:
      - GDB_HEAP_SIZE=4g
      - GDB_JAVA_OPTS=-Xmx4g
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:7200/rest/repositories"]
      interval: 30s
      timeout: 10s
      retries: 3

  # 对象存储 - MinIO
  minio:
    image: minio/minio:RELEASE.2024-11-20
    ports:
      - "9000:9000"
      - "9001:9001"
    volumes:
      - ./data/minio:/data
    environment:
      - MINIO_ROOT_USER=${MINIO_ROOT_USER}
      - MINIO_ROOT_PASSWORD=${MINIO_ROOT_PASSWORD}
    command: server /data --console-address ":9001"
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:9000/minio/health/live"]
      interval: 30s
      timeout: 10s
      retries: 3

  # 关系数据库 - PostgreSQL
  postgres:
    image: postgres:16
    ports:
      - "5432:5432"
    volumes:
      - ./data/postgres:/var/lib/postgresql/data
    environment:
      - POSTGRES_DB=hfsco
      - POSTGRES_USER=hfsco
      - POSTGRES_PASSWORD=${POSTGRES_PASSWORD}
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U hfsco -d hfsco"]
      interval: 30s
      timeout: 10s
      retries: 3

  # 缓存 - Redis
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - ./data/redis:/data
    command: redis-server --appendonly yes --maxmemory 2gb --maxmemory-policy allkeys-lru
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 30s
      timeout: 10s
      retries: 3

  # 全文检索 - Elasticsearch
  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:8.15.0
    ports:
      - "9200:9200"
      - "9300:9300"
    volumes:
      - ./data/elasticsearch:/usr/share/elasticsearch/data
    environment:
      - discovery.type=single-node
      - xpack.security.enabled=false
      - ES_JAVA_OPTS=-Xms2g -Xmx2g
    healthcheck:
      test: ["CMD-SHELL", "curl -f http://localhost:9200/_cluster/health || exit 1"]
      interval: 30s
      timeout: 10s
      retries: 3

  # 本体构建管线
  ontology-builder:
    build:
      context: .
      dockerfile: Dockerfile
    volumes:
      - ./config:/app/config
      - ./data:/app/data
      - ./src:/app/src
      - ./sparql:/app/sparql
    environment:
      - PYTHONPATH=/app/src
    depends_on:
      - fuseki
      - neo4j
      - graphdb
      - postgres
      - redis
    command: python run_full_pipeline.py
    profiles:
      - pipeline
```

---

## 环境变量配置 (.env)

```bash
# .env 文件
# Fuseki
FUSEKI_ADMIN_PASSWORD=your_secure_password

# Neo4j
NEO4J_PASSWORD=your_secure_password

# PostgreSQL
POSTGRES_PASSWORD=your_secure_password

# MinIO
MINIO_ROOT_USER=minioadmin
MINIO_ROOT_PASSWORD=your_secure_password
```

---

## 生产环境部署清单

### 服务器规格建议

| 组件 | CPU | 内存 | 磁盘 | 网络 |
|------|-----|------|------|------|
| 最小配置 | 8 vCPU | 32 GB | 500 GB SSD | 1 Gbps |
| 推荐配置 | 16 vCPU | 64 GB | 1 TB NVMe | 10 Gbps |
| 高可用配置 | 32 vCPU × 3 | 128 GB × 3 | 2 TB NVMe × 3 | 10 Gbps 内网 |

### 存储规划

| 数据类型 | 存储位置 | 备份频率 | 保留策略 |
|----------|----------|----------|----------|
| 本体 TTL 文件 | Git + MinIO | 每日 | 永久 |
| 三元组数据 | Fuseki/GraphDB/Neo4j 卷 | 每日增量 + 周全量 | 90 天增量 + 1 年全量 |
| 关系数据 | PostgreSQL 卷 | 每日增量 + 周全量 | 90 天增量 + 1 年全量 |
| 对象存储 | MinIO | 实时同步 | 永久 (版本控制) |
| 日志 | Elasticsearch + 文件 | 实时 | 30 天热 + 1 年冷 |

### 网络安全

```yaml
# docker-compose.yml 网络配置
networks:
  hfsco-internal:
    driver: bridge
    internal: true  # 仅内部通信
  hfsco-external:
    driver: bridge
    # 仅暴露必要端口

services:
  fuseki:
    networks:
      - hfsco-internal
      - hfsco-external  # 仅暴露 3030
    ports:
      - "127.0.0.1:3030:3030"  # 仅本机访问

  neo4j:
    networks:
      - hfsco-internal
    # 不暴露外部端口

  # 通过反向代理访问
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
    depends_on:
      - fuseki
      - neo4j
```

---

## 部署脚本

```bash
#!/bin/bash
# deploy.sh - 一键部署脚本

set -e

echo "🚀 开始部署 HFSCO 生产环境..."

# 1. 检查环境
check_env() {
    if [ ! -f .env ]; then
        echo "❌ 缺少 .env 文件，请复制 .env.example 并配置"
        exit 1
    fi
    
    # 检查 Docker
    if ! command -v docker &> /dev/null; then
        echo "❌ Docker 未安装"
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        echo "❌ Docker Compose 未安装"
        exit 1
    fi
}

# 2. 创建必要目录
create_dirs() {
    mkdir -p data/{fuseki,neo4j,graphdb,postgres,redis,elasticsearch,minio}
    mkdir -p config/fuseki
    chmod -R 755 data/
}

# 3. 拉取镜像
pull_images() {
    echo "📦 拉取 Docker 镜像..."
    docker-compose pull
}

# 4. 启动服务
start_services() {
    echo "🚀 启动服务..."
    docker-compose up -d
    
    # 等待服务就绪
    echo "⏳ 等待服务启动..."
    sleep 30
    
    # 健康检查
    check_health
}

# 4. 健康检查
check_health() {
    local services=("fuseki:3030" "neo4j:7474" "graphdb:7200" "minio:9000" "postgres:5432" "redis:6379" "elasticsearch:9200")
    
    for service in "${services[@]}"; do
        IFS=':' read -r name port <<< "$service"
        echo "🔍 检查 $name..."
        for i in {1..30}; do
            if curl -f -s "http://localhost:$port" > /dev/null 2>&1 || \
               (command -v nc &> /dev/null && nc -z localhost $port); then
                echo "✅ $name 就绪"
                break
            fi
            sleep 2
        done
    done
}

# 5. 加载本体
load_ontology() {
    echo "📚 加载本体到 Fuseki..."
    curl -X POST -H "Content-Type: text/turtle" \
      --data-binary @data/processed/ontology_merged.ttl \
      http://localhost:3030/hfsco/data
    
    # 验证加载
    count=$(curl -s "http://localhost:3030/hfsco/query?query=SELECT%20(COUNT(*)%20AS%20%3Fc)%20WHERE%20%7B%20%3Fs%20a%20owl%3AClass%20%7D" | jq -r '.results.bindings[0].c.value')
    echo "✅ 加载完成，类数量: $count"
}

# 主流程
main() {
    check_env
    create_dirs
    pull_images
    start_services
    load_ontology
    echo "🎉 部署完成！"
    echo "📊 访问 Fuseki: http://localhost:3030"
    echo "📊 访问 Neo4j: http://localhost:7474"
    echo "📊 访问 GraphDB: http://localhost:7200"
    echo "📊 访问 MinIO: http://localhost:9001"
}

main "$@"
```

---

## 监控与告警

```yaml
# docker-compose.monitoring.yml
version: '3.8'

services:
  prometheus:
    image: prom/prometheus:v2.47
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus-data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'

  grafana:
    image: grafana/grafana:10.2
    ports:
      - "3001:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=${GRAFANA_PASSWORD}
      - GF_INSTALL_PLUGINS=grafana-piechart-panel
    volumes:
      - grafana-data:/var/lib/grafana
      - ./grafana/dashboards:/etc/grafana/provisioning/dashboards
      - ./grafana/datasources:/etc/grafana/provisioning/datasources
    depends_on:
      - prometheus

  cadvisor:
    image: gcr.io/cadvisor/cadvisor:v0.47
    ports:
      - "8080:8080"
    volumes:
      - /:/rootfs:ro
      - /var/run:/var/run:ro
      - /sys:/sys:ro
      - /var/lib/docker/:/var/lib/docker:ro
      - /dev/disk/:/dev/disk:ro
    devices:
      - /dev/kmsg

volumes:
  prometheus-data:
  grafana-data:
```

---

## 备份与恢复

```bash
#!/bin/bash
# backup.sh - 自动备份脚本

BACKUP_DIR="/backup/hfsco/$(date +%Y%m%d_%H%M%S)"
mkdir -p "$BACKUP_DIR"

echo "📦 开始备份..."

# 1. 备份本体文件
echo "📚 备份本体文件..."
cp -r data/processed "$BACKUP_DIR/ontology"
cp -r config "$BACKUP_DIR/config"

# 2. 备份三元组存储
echo "🗄️ 备份三元组存储..."
# Fuseki
docker exec fuseki /fuseki/sparql --query="CONSTRUCT { ?s ?p ?o } WHERE { ?s ?p ?o }" > "$BACKUP_DIR/fuseki_backup.ttl"
# Neo4j
docker exec neo4j neo4j-admin database dump neo4j --to-path=/backups
docker cp neo4j:/backups/neo4j.dump "$BACKUP_DIR/neo4j.dump"
# GraphDB
docker exec graphdb curl -X POST "http://localhost:7200/rest/repositories/hfsco/export" > "$BACKUP_DIR/graphdb_export.ttl"

# 3. 备份关系数据库
echo "🗃️ 备份 PostgreSQL..."
docker exec postgres pg_dump -U hfsco hfsco > "$BACKUP_DIR/postgres_dump.sql"

# 4. 备份对象存储
echo "📦 备份 MinIO..."
mc mirror minio/hfsco "$BACKUP_DIR/minio/"

# 5. 压缩归档
echo "🗜️ 压缩归档..."
tar -czf "${BACKUP_DIR}.tar.gz" -C "$(dirname "$BACKUP_DIR")" "$(basename "$BACKUP_DIR")"
rm -rf "$BACKUP_DIR"

echo "✅ 备份完成: ${BACKUP_DIR}.tar.gz"

# 清理 30 天前的备份
find /backup/hfsco -name "*.tar.gz" -mtime +30 -delete
```

---

## 恢复流程

```bash
#!/bin/bash
# restore.sh - 从备份恢复

BACKUP_FILE="$1"
if [ -z "$BACKUP_FILE" ]; then
    echo "用法: $0 <backup_file.tar.gz>"
    exit 1
fi

echo "🔄 从 $BACKUP_FILE 恢复..."

# 1. 解压
TEMP_DIR=$(mktemp -d)
tar -xzf "$BACKUP_FILE" -C "$TEMP_DIR"

# 2. 恢复本体文件
cp -r "$TEMP_DIR/ontology" data/processed
cp -r "$TEMP_DIR/config" config

# 2. 恢复三元组存储
# Fuseki
curl -X POST -H "Content-Type: text/turtle" \
  --data-binary @$TEMP_DIR/fuseki_backup.ttl \
  http://localhost:3030/hfsco/data

# Neo4j
docker cp $TEMP_DIR/neo4j.dump neo4j:/backups/
docker exec neo4j neo4j-admin database load neo4j --from-path=/backups

# 3. 恢复 PostgreSQL
docker exec -i postgres psql -U hfsco hfsco < $TEMP_DIR/postgres_dump.sql

# 4. 恢复 MinIO
mc mirror $TEMP_DIR/minio minio/hfsco

echo "✅ 恢复完成"
```