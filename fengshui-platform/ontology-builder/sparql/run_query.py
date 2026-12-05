#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SPARQL 查询运行器
支持从文件加载查询、参数替换、执行、结果导出
"""

import argparse
import csv
import json
import re
import sys
from math import isfinite
from pathlib import Path
from typing import Dict, List, Optional, Any
from urllib.parse import urlsplit

import requests
from loguru import logger
from rdflib import URIRef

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
        
        section_pattern = re.compile(
            r"^#\s*-+\s*\r?\n#\s*(Q\d+):\s*.*?\r?\n#\s*-+\s*$",
            re.MULTILINE,
        )
        sections = list(section_pattern.finditer(content))
        section_index = next(
            (
                index
                for index, section in enumerate(sections)
                if section.group(1) == query_id
            ),
            None,
        )
        if section_index is None:
            logger.error(f"未找到查询: {domain}:{query_id}")
            return None

        section = sections[section_index]
        section_end = (
            sections[section_index + 1].start()
            if section_index + 1 < len(sections)
            else len(content)
        )
        query_body = content[section.end():section_end].strip()
        prefixes = re.findall(
            r"^PREFIX\s+\S+:\s*<[^>]+>\s*$",
            content[:sections[0].start()],
            re.MULTILINE | re.IGNORECASE,
        )
        query = "\n".join(prefixes + [query_body])
        self.query_cache[cache_key] = query
        return query
    
    def substitute_params(self, query: str, params: Dict[str, Any]) -> str:
        """替换查询中的参数"""
        result = query
        for key, value in params.items():
            if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key):
                raise ValueError(f"无效的 SPARQL 参数名: {key}")

            pattern = re.compile(
                rf"(VALUES\s+\?{re.escape(key)}\s*\{{)\s*[^{{}}]*\s*(\}})",
                re.IGNORECASE,
            )
            result, replacements = pattern.subn(
                lambda match: (
                    f"{match.group(1)} {self._format_sparql_value(value)} "
                    f"{match.group(2)}"
                ),
                result,
                count=1,
            )
            if replacements == 0:
                raise ValueError(f"查询没有参数占位符: {key}")
        return result
    
    def _format_sparql_value(self, value: Any) -> str:
        """格式化 SPARQL 值"""
        if isinstance(value, bool):
            return "true" if value else "false"
        if isinstance(value, int):
            return str(value)
        if isinstance(value, float):
            if not isfinite(value):
                raise ValueError("SPARQL 数值参数必须是有限值")
            return str(value)
        if isinstance(value, str):
            if re.fullmatch(
                r"[A-Za-z][A-Za-z0-9_-]*:[A-Za-z_][A-Za-z0-9._~-]*", value
            ):
                return value
            parsed_uri = urlsplit(value)
            if parsed_uri.scheme in {"http", "https"}:
                if (
                    not parsed_uri.netloc
                    or any(char.isspace() or char in '<>"' for char in value)
                ):
                    raise ValueError("SPARQL URI 参数格式无效")
                return URIRef(value).n3()
            return json.dumps(value, ensure_ascii=False)
        if isinstance(value, list):
            return " ".join(self._format_sparql_value(item) for item in value)
        raise TypeError(f"不支持的 SPARQL 参数类型: {type(value).__name__}")
    
    def execute(self, domain: str, query_id: str, params: Optional[Dict] = None,
                output_format: str = "json", limit: Optional[int] = None) -> Dict:
        """执行查询"""
        accept_headers = {
            "json": "application/sparql-results+json",
            "csv": "text/csv",
            "tsv": "text/tab-separated-values",
        }
        if output_format not in accept_headers:
            raise ValueError(f"不支持的结果格式: {output_format}")
        if limit is not None and (
            isinstance(limit, bool) or not isinstance(limit, int) or limit < 1
        ):
            raise ValueError("limit 必须是大于 0 的整数")

        query = self.get_query(domain, query_id)
        if not query:
            return {"error": f"查询不存在: {domain}:{query_id}"}
        
        # 参数替换
        if params:
            query = self.substitute_params(query, params)
        
        # 添加 LIMIT
        if limit is not None and "LIMIT" not in query.upper():
            query = query.rstrip() + f"\nLIMIT {limit}"
        
        logger.info(f"执行查询: {domain}:{query_id}")
        if params:
            logger.info(f"参数: {params}")
        
        try:
            headers = {
                "Accept": accept_headers[output_format],
                "Content-Type": "application/x-www-form-urlencoded"
            }
            data = {"query": query}
            
            response = requests.post(self.endpoint, headers=headers, data=data, timeout=60)
            response.raise_for_status()
            
            if output_format == "json":
                return response.json()
            return {output_format: response.text}
                
        except requests.exceptions.RequestException as e:
            logger.error(f"查询执行失败: {e}")
            return {"error": str(e), "query": query[:500]}
    
    def export_results(self, results: Dict, output_path: Path, format: str = "csv"):
        """导出结果"""
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if format == "json":
            output_path.write_text(
                json.dumps(results, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            logger.info(f"JSON 导出完成: {output_path}")
            return

        if format in {"csv", "tsv"} and format in results:
            output_path.write_text(results[format], encoding="utf-8")
            logger.info(f"{format.upper()} 导出完成: {output_path}")
            return

        if format != "csv" or "results" not in results:
            raise ValueError(f"无法将结果导出为 {format}")

        bindings = results["results"].get("bindings")
        if bindings is None:
            raise ValueError("SPARQL JSON 结果缺少 bindings")

        vars_list = results.get("head", {}).get("vars", [])
        if not vars_list:
            vars_set = set()
            for binding in bindings:
                vars_set.update(binding.keys())
            vars_list = sorted(vars_set)

        if format == "csv":
            with output_path.open("w", newline="", encoding="utf-8") as csv_file:
                writer = csv.DictWriter(csv_file, fieldnames=vars_list)
                writer.writeheader()
                for binding in bindings:
                    row = {var: binding.get(var, {}).get("value", "") for var in vars_list}
                    writer.writerow(row)
            logger.info(f"CSV 导出完成: {output_path} ({len(bindings)} 行)")
    
    def health_check(self) -> bool:
        """检查端点健康状态"""
        try:
            test_query = "ASK { ?s a owl:Class }"
            response = requests.post(self.endpoint, 
                data={"query": test_query},
                headers={"Accept": "application/sparql-results+json"},
                timeout=10)
            return response.status_code == 200
        except requests.exceptions.RequestException as exc:
            logger.warning(f"SPARQL 端点健康检查失败: {exc}")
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
        else:
            print(result[args.format])


if __name__ == "__main__":
    main()