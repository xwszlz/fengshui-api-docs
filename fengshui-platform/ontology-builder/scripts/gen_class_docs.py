#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动生成类文档页面
从本体 TTL 文件解析类定义，生成 MkDocs 页面
"""

import re
from pathlib import Path
from rdflib import Graph, URIRef, RDF, RDFS, OWL, XSD
from loguru import logger

logger.remove()
logger.add(lambda msg: print(msg, end=""), level="INFO", format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>")

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def load_ontology():
    """加载合并后的本体"""
    g = Graph()
    g.parse(PROJECT_ROOT / "data" / "processed" / "ontology_merged.ttl", format='turtle')
    return g


def extract_classes(g):
    """提取所有类及其元数据"""
    classes = []
    
    for cls in g.subjects(RDF.type, OWL.Class):
        cls_uri = str(cls)
        
        # 跳过 owl:Thing, owl:Nothing 等内置
        if cls_uri.startswith("http://www.w3.org/") or cls_uri.startswith("http://purl.obolibrary.org/obo/bfo/"):
            continue
            
        # 获取标签
        labels_zh = [str(l) for l in g.objects(cls, RDFS.label) if l.language == 'zh']
        labels_en = [str(l) for l in g.objects(cls, RDFS.label) if l.language == 'en']
        
        # 获取注释
        comments = [str(c) for c in g.objects(cls, RDFS.comment) if c.language == 'zh']
        
        # 获取来源
        sources = [str(s) for s in g.objects(cls, URIRef("http://purl.org/dc/terms/source"))]
        
        # 获取父类
        parents = []
        for p in g.objects(cls, RDFS.subClassOf):
            if not str(p).startswith("http://www.w3.org/") and not str(p).startswith("http://purl.obolibrary.org/obo/bfo/"):
                parents.append(str(p))
        
        # 获取 BFO 对齐
        bfo_align = []
        for p in g.objects(cls, RDFS.subClassOf):
            if str(p).startswith("http://purl.obolibrary.org/obo/bfo/2.0#"):
                bfo_align.append(str(p))
        
        # 确定命名空间
        ns = "unknown"
        for prefix, uri in [
            ("hfsco", "http://huyanzhao.org/ontology/hfsco#"),
            ("hfsco-yj", "http://huyanzhao.org/ontology/hfsco/yijing#"),
            ("hfsco-geo", "http://huyanzhao.org/ontology/hfsco/geography#"),
            ("hfsco-eco", "http://huyanzhao.org/ontology/hfsco/ecology#"),
            ("hfsco-act", "http://huyanzhao.org/ontology/hfsco/actuarial#"),
            ("hfsco-ext", "http://huyanzhao.org/ontology/hfsco/extension#"),
        ]:
            if cls_uri.startswith(uri):
                ns = prefix
                break
        
        local_name = cls_uri.split('#')[-1] if '#' in cls_uri else cls_uri.split('/')[-1]
        
        classes.append({
            "uri": cls_uri,
            "namespace": ns,
            "local_name": local_name,
            "label_zh": labels_zh[0] if labels_zh else "",
            "label_en": labels_en[0] if labels_en else "",
            "comment": comments[0] if comments else "",
            "sources": sources,
            "parents": parents,
            "bfo_alignment": bfo_align,
        })
    
    return sorted(classes, key=lambda x: (x["namespace"], x["local_name"]))


def generate_class_page(cls):
    """生成单个类的 Markdown 页面"""
    
    # 确定输出路径
    ns_dir_map = {
        "hfsco": "core",
        "hfsco-yj": "yijing",
        "hfsco-geo": "geography",
        "hfsco-eco": "ecology",
        "hfsco-act": "actuarial",
        "hfsco-ext": "extension",
    }
    
    domain_dir = ns_dir_map.get(cls["namespace"], "core")
    output_dir = PROJECT_ROOT / "docs_src" / "domains" / domain_dir / "classes"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    output_file = output_dir / f"{cls['local_name'].lower()}.md"
    
    # 构建父类链接
    parent_links = []
    for p in cls["parents"]:
        p_local = p.split('#')[-1] if '#' in p else p.split('/')[-1]
        p_ns = "unknown"
        for prefix, uri in [
            ("hfsco", "http://huyanzhao.org/ontology/hfsco#"),
            ("hfsco-yj", "http://huyanzhao.org/ontology/hfsco/yijing#"),
            ("hfsco-geo", "http://huyanzhao.org/ontology/hfsco/geography#"),
            ("hfsco-eco", "http://huyanzhao.org/ontology/hfsco/ecology#"),
            ("hfsco-act", "http://huyanzhao.org/ontology/hfsco/actuarial#"),
        ]:
            if p.startswith(uri):
                p_ns = prefix
                break
        p_domain = {"hfsco": "core", "hfsco-yj": "yijing", "hfsco-geo": "geography", 
                    "hfsco-eco": "ecology", "hfsco-act": "actuarial"}.get(p_ns, "core")
        parent_links.append(f"[{p_local}](../{p_domain}/classes/{p_local.lower()}.md)")
    
    # BFO 对齐链接
    bfo_links = []
    for b in cls["bfo_alignment"]:
        b_local = b.split('#')[-1] if '#' in b else b.split('/')[-1]
        bfo_links.append(f"[{b_local}](http://purl.obolibrary.org/obo/bfo/2.0#{b_local})")
    
    content = f"""# {cls["label_zh"]} ({cls["label_en"]})

> **IRI**: `{cls["uri"]}`
> **命名空间**: `{cls["namespace"]}`
> **本地名**: `{cls["local_name"]}`

## 定义

{cls["comment"] or "暂无定义"}

## 标签

- **中文**: {cls["label_zh"] or "无"}
- **英文**: {cls["label_en"] or "无"}

## 来源

{chr(10).join(f"- {s}" for s in cls["sources"]) if cls["sources"] else "暂无来源标注"}

## 层级关系

### 父类
{chr(10).join(f"- {link}" for link in parent_links) if parent_links else "无 (根类)"}

### BFO 对齐
{chr(10).join(f"- {link}" for link in bfo_links) if bfo_links else "无 BFO 直接对齐"}

## 关键属性

_待补充：列出该类关键的对象属性和数据属性_

## 实例示例

_待补充：列出该类的典型实例_

## SPARQL 查询

```sparql
PREFIX hfsco: <http://huyanzhao.org/ontology/hfsco#>
PREFIX hfsco-yj: <http://huyanzhao.org/ontology/hfsco/yijing#>
PREFIX hfsco-geo: <http://huyanzhao.org/ontology/hfsco/geography#>
PREFIX hfsco-eco: <http://huyanzhao.org/ontology/hfsco/ecology#>
PREFIX hfsco-act: <http://huyanzhao.org/ontology/hfsco/actuarial#>

SELECT ?instance ?label WHERE {{
    ?instance a <{cls["uri"]}> .
    ?instance rdfs:label ?label .
}}
```

---

*自动生成于 {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
    
    output_file.write_text(content, encoding='utf-8')
    return output_file


def main():
    logger.info("加载本体...")
    g = load_ontology()
    
    logger.info("提取类...")
    classes = extract_classes(g)
    logger.info(f"共提取 {len(classes)} 个类")
    
    logger.info("生成类页面...")
    generated = 0
    for cls in classes:
        try:
            output_file = generate_class_page(cls)
            generated += 1
        except Exception as e:
            logger.error(f"生成失败 {cls['local_name']}: {e}")
    
    logger.info(f"成功生成 {generated} 个类页面")


if __name__ == "__main__":
    main()