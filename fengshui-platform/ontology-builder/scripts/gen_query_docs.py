#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动生成查询文档页面
从 query_catalog.json 和 .sparql 文件生成 MkDocs 页面
"""

import json
import re
from pathlib import Path

from loguru import logger

logger.remove()
logger.add(
    lambda msg: print(msg, end=""),
    level="INFO",
    format=(
        "<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
        "<level>{message}</level>"
    ),
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def load_catalog():
    """加载查询目录"""
    catalog_path = PROJECT_ROOT / "sparql" / "query_catalog.json"
    with open(catalog_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def parse_sparql_file(file_path):
    """解析 SPARQL 文件，提取查询块"""
    content = file_path.read_text(encoding='utf-8')
    
    # 分割查询块
    pattern = r'# -+\s*\n# (Q\d+): (.+?)\s*\n# -+(.+?)(?=\n# -+|$)'
    matches = re.findall(pattern, content, re.DOTALL)
    
    queries = {}
    for qid, title, body in matches:
        # 提取参数
        params = []
        param_match = re.search(r'# 参数: (.+)', body)
        if param_match:
            param_text = param_match.group(1)
            # 简单解析参数
            params = [p.strip() for p in param_text.split(',')]
        
        # 提取描述
        desc_match = re.search(r'# 描述: (.+)', body)
        description = desc_match.group(1) if desc_match else ""
        
        # 清理查询体
        query_body = re.sub(r'# 参数: .+', '', body)
        query_body = re.sub(r'# 描述: .+', '', query_body)
        query_body = query_body.strip()
        
        queries[qid] = {
            "title": title.strip(),
            "description": description.strip(),
            "params": params,
            "query": query_body,
        }
    
    return queries


def generate_domain_query_page(domain_key, domain_info, queries):
    """生成领域查询索引页面"""
    
    domain_dir_map = {
        "core": "core",
        "yijing": "yijing", 
        "geography": "geography",
        "ecology": "ecology",
        "actuarial": "actuarial",
        "cross_domain": "cross_domain",
    }
    
    output_dir = PROJECT_ROOT / "docs_src" / "sparql"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    output_file = output_dir / f"{domain_dir_map.get(domain_key, domain_key)}.md"
    
    domain_name = domain_info["name"]
    query_list = domain_info.get("queries", [])
    
    content = f"""# {domain_name} 查询模板

> 文件: `{domain_info['file']}`<br>
> 说明: {domain_info['description']}<br>
> 查询数: {len(query_list)}

---

## 查询列表

"""
    
    for q in query_list:
        qid = q["id"]
        q_detail = queries.get(qid, {})
        params_str = f" [参数: {', '.join(q.get('params', []))}]" if q.get('params') else ""
        
        content += f"""### {qid}: {q['name']}{params_str}

**描述**: {q.get('description', q_detail.get('description', '无描述'))}

**参数**: {', '.join(q.get('params', [])) if q.get('params') else '无'}

**查询预览**:
```sparql
{q_detail.get('query', '查询内容需查看源文件')[:500]}...
```

**运行命令**:
```bash
python sparql/run_query.py --query {domain_key}:{qid} \
  --format csv --output {domain_key}_{qid.lower()}.csv
```

---

"""
    
    content += f"""

## 运行所有查询

```bash
# 运行该领域所有查询并导出 CSV
for q in {query_list}; do
  qid=$(echo $q | cut -d: -f2)
  python sparql/run_query.py --query {domain_key}:$qid --format csv --output {domain_key}_$qid.csv
done
```

## 参考

- [查询库概览](overview.md)
- [交互查询台](console.md)

查询元数据源文件：`sparql/query_catalog.json`。
"""
    
    content = "\n".join(line.rstrip() for line in content.splitlines()) + "\n"
    output_file.write_text(content, encoding="utf-8")
    return output_file


def main():
    logger.info("加载查询目录...")
    catalog = load_catalog()
    
    logger.info("解析 SPARQL 文件...")
    all_queries = {}
    for domain_key, domain_info in catalog.get("domains", {}).items():
        file_path = PROJECT_ROOT / "sparql" / domain_info["file"]
        if file_path.exists():
            queries = parse_sparql_file(file_path)
            all_queries.update(queries)
            logger.info(f"  {domain_key}: 解析 {len(queries)} 个查询")
    
    logger.info("生成领域查询页面...")
    for domain_key, domain_info in catalog.get("domains", {}).items():
        try:
            output_file = PROJECT_ROOT / "docs_src" / "sparql" / f"{domain_key}.md"
            if output_file.exists():
                logger.info(f"  保留现有文档: {output_file}")
                continue
            output_file = generate_domain_query_page(domain_key, domain_info, all_queries)
            logger.info(f"  生成: {output_file}")
        except Exception as e:
            logger.error(f"生成失败 {domain_key}: {e}")
    
    logger.info("完成")


if __name__ == "__main__":
    main()