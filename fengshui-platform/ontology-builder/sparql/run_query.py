#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SPARQL 查询运行器
支持从文件加载查询、参数替换、执行、结果导出
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any
from urllib.parse import urlencode
import requests
from loguru import logger

logger.remove()
logger.add(lambda msg: print(msg, end=""), level="INFO", format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>")


class QueryRunner:
    """SPARQL 查询运行器"""
    
    def __init__(self, endpoint: str = "http://localhost:3030/hfsco/query", 
                 catalog_path: Optional[Path] = None):
        self.endpoint = endpoint
        self.catalog_path = catalog_path or Path(__file__).parent / "query_catalog.json"
        self.catalog = self._load_catalog()
        self.query_cache = {}
        
    def _load_catalog(self) -> Dict:
        """加载查询目录"""
        if self.catalog_path.exists():
            with open(self.catalog_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"domains": {}}
    
    def list_queries(self) -> List[Dict]:
        """列出所有可用查询"""
        queries = []
        for domain_key, domain_info in self.catalog.get("domains", {}).items():
            for q in domain_info.get("queries", []):
                queries.append({
                    "domain": domain_key,
                    "id": q["id"],
                    "name": q["name"],
                    "description": q.get("description", ""),
                    "params": q.get("params", []),
                    "file": domain_info.get("file", "")
                })
        return queries
    
    def get_query(self, domain: str, query_id: str) -> Optional[str]:
        """获取查询字符串"""
        cache_key = f"{domain}:{query_id}"
        if cache_key in self.query_cache:
            return self.query_cache[cache_key]
        
        domain_info = self.catalog.get("domains", {}).get(domain)
        if not domain_info:
            return None
            
        query_file = Path(__file__).parent / domain_info["file"]
        if not query_file.exists():
            logger.error(f"查询文件不存在: {query_file}")
            return None
            
        content = query_file.read_text(encoding='utf-8')
        
        # 解析查询块
        pattern = rf'# -+\s*\n# {query_id}: (.+?)\s*\n# -+(.+?)(?=\n# -+|$)'
        match = re.search(pattern, content, re.DOTALL)
        if not match:
            logger.error(f"未找到查询: {domain}:{query_id}")
            return None
            
        query = match.group(2).strip()
        self.query_cache[cache_key] = query
        return query
    
    def substitute_params(self, query: str, params: Dict[str, Any]) -> str:
        """替换查询中的参数"""
        result = query
        for key, value in params.items():
            # 支持 VALUES 语法替换
            if isinstance(value, str) and value.startswith("http"):
                # URI 值
                result = result.replace(f'{{{key}}}', f'<{value}>')
                result = result.replace(f'"{key}"', f'<{value}>')
            elif isinstance(value, (int, float)):
                result = result.replace(f'{{{key}}}', str(value))
                result = result.replace(f'"{key}"', str(value))
            else:
                # 字符串字面量
                escaped = value.replace('"', '\\"')
                result = result.replace(f'{{{key}}}', f'"{escaped}"')
                result = result.replace(f'"{key}"', f'"{escaped}"')
                
            # 处理 VALUES 语句中的占位符
            result = re.sub(
                rf'VALUES\s+\?{re.escape(key)}\s+\{{\s*[^}}]+\s*\}}',
                f'VALUES ?{key} {{ {self._format_sparql_value(value)} }}',
                result
            )
        return result
    
    def _format_sparql_value(self, value: Any) -> str:
        """格式化 SPARQL 值"""
        if isinstance(value, str):
            if value.startswith("http"):
                return f'<{value}>'
            return f'"{value}"'
        elif isinstance(value, (int, float)):
            return str(value)
        elif isinstance(value, list):
            return ' '.join(self._format_sparql_value(v) for v in value)
        return f'"{str(value)}"'
    
    def execute(self, domain: str, query_id: str, params: Optional[Dict] = None,
                output_format: str = "json", limit: Optional[int] = None) -> Dict:
        """执行查询"""
        query = self.get_query(domain, query_id)
        if not query:
            return {"error": f"查询不存在: {domain}:{query_id}"}
        
        # 参数替换
        if params:
            query = self.substitute_params(query, params)
        
        # 添加 LIMIT
        if limit and "LIMIT" not in query.upper():
            query = query.rstrip() + f"\nLIMIT {limit}"
        
        logger.info(f"执行查询: {domain}:{query_id}")
        if params:
            logger.info(f"参数: {params}")
        
        try:
            headers = {
                "Accept": f"application/sparql-results+{output_format}",
                "Content-Type": "application/x-www-form-urlencoded"
            }
            data = {"query": query}
            
            response = requests.post(self.endpoint, headers=headers, data=data, timeout=60)
            response.raise_for_status()
            
            if output_format == "json":
                return response.json()
            elif output_format == "csv":
                return {"csv": response.text}
            else:
                return {"raw": response.text}
                
        except requests.exceptions.RequestException as e:
            logger.error(f"查询执行失败: {e}")
            return {"error": str(e), "query": query[:500]}
    
    def export_results(self, results: Dict, output_path: Path, format: str = "csv"):
        """导出结果"""
        if "results" not in results or "bindings" not in results["results"]:
            logger.warning("无有效结果可导出")
            return
            
        bindings = results["results"]["bindings"]
        if not bindings:
            logger.warning("结果为空")
            return
            
        if format == "csv":
            # 获取所有变量名
            vars_set = set()
            for binding in bindings:
                vars_set.update(binding.keys())
            vars_list = sorted(vars_set)
            
            # 写 CSV
            import csv
            with open(output_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=vars_list)
                writer.writeheader()
                for binding in bindings:
                    row = {var: binding.get(var, {}).get("value", "") for var in vars_list}
                    writer.writerow(row)
            logger.info(f"CSV 导出完成: {output_path} ({len(bindings)} 行)")
            
        elif format == "json":
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            logger.info(f"JSON 导出完成: {output_path}")
    
    def health_check(self) -> bool:
        """检查端点健康状态"""
        try:
            test_query = "ASK { ?s a owl:Class }"
            response = requests.post(self.endpoint, 
                data={"query": test_query},
                headers={"Accept": "application/sparql-results+json"},
                timeout=10)
            return response.status_code == 200
        except:
            return False


def main():
    parser = argparse.ArgumentParser(description="HFSCO SPARQL 查询运行器")
    parser.add_argument("--endpoint", default="http://localhost:3030/hfsco/query",
                        help="SPARQL 端点 URL")
    parser.add_argument("--catalog", help="查询目录 JSON 路径")
    parser.add_argument("--list", action="store_true", help="列出所有可用查询")
    parser.add_argument("--query", help="查询标识 (格式: domain:Q1)")
    parser.add_argument("--params", help="查询参数 (JSON 字符串)")
    parser.add_argument("--limit", type=int, help="结果限制数")
    parser.add_argument("--output", help="输出文件路径")
    parser.add_argument("--format", choices=["json", "csv", "tsv"], default="json",
                        help="输出格式")
    parser.add_argument("--health", action="store_true", help="检查端点健康状态")
    
    args = parser.parse_args()
    
    runner = QueryRunner(args.endpoint, Path(args.catalog) if args.catalog else None)
    
    if args.health:
        healthy = runner.health_check()
        print(f"端点健康状态: {'✅ 正常' if healthy else '❌ 异常'}")
        sys.exit(0 if healthy else 1)
    
    if args.list:
        queries = runner.list_queries()
        print(f"\n可用查询 ({len(queries)} 个):")
        print("=" * 80)
        for q in queries:
            params_str = f" [参数: {', '.join(q['params'])}]" if q['params'] else ""
            print(f"  {q['domain']}:{q['id']} - {q['name']}{params_str}")
            print(f"    {q['description']}")
        return
    
    if not args.query:
        parser.print_help()
        return
    
    # 解析 domain:Q1 格式
    if ":" not in args.query:
        print("错误: 查询格式应为 domain:Q1 (如 core:Q1)")
        sys.exit(1)
    
    domain, query_id = args.query.split(":", 1)
    
    params = {}
    if args.params:
        try:
            params = json.loads(args.params)
        except json.JSONDecodeError as e:
            print(f"参数解析失败: {e}")
            sys.exit(1)
    
    result = runner.execute(domain, query_id, params, 
                           output_format=args.format, limit=args.limit)
    
    if "error" in result:
        print(f"执行失败: {result['error']}")
        if "query" in result:
            print(f"查询片段: {result['query']}")
        sys.exit(1)
    
    # 输出结果
    if args.output:
        output_path = Path(args.output)
        runner.export_results(result, output_path, args.format)
    else:
        # 标准输出
        if args.format == "json":
            print(json.dumps(result, ensure_ascii=False, indent=2))
        elif "csv" in result:
            print(result["csv"])
        else:
            print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()