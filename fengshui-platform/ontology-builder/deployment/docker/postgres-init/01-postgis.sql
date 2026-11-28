-- PostGIS 扩展初始化
-- 说明：本文件只在 postgres 数据卷首次初始化时由 /docker-entrypoint-initdb.d 自动执行。
-- 若数据库已存在，需手动执行：
--   docker exec fengshui-postgres psql -U fengshui -d fengshui -c "CREATE EXTENSION IF NOT EXISTS postgis;"

CREATE EXTENSION IF NOT EXISTS postgis;

-- 校验
SELECT PostGIS_Version();
