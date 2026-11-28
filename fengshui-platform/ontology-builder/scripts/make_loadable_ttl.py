#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成可被 Jena/Fuseki 加载的 TTL 副本（additive-only，不改原文件）

背景：data/processed/ontology_merged.ttl 由 rdflib 序列化，
把 584 处字面量（"日期"、true、数值等）当成了三元组主语并加了 owl:sameAs 自环。
RDF 规范不允许字面量做主语，Jena 解析直接报 "Out of place: [KEYWORD:true]"。

处理：按空行分块，丢弃"块首是非 URI 主语（字面量 / true / false / 裸数字）"的块，
其余块原样保留。生成 *_loadable.ttl 供 Fuseki 加载。

用法：
    python scripts/make_loadable_ttl.py
输出：
    data/processed/ontology_merged_loadable.ttl
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "processed" / "ontology_merged.ttl"
DST = ROOT / "data" / "processed" / "ontology_merged_loadable.ttl"

# 合法主语：前缀名:local、<IRI>、@prefix 声明、注释、空白
LEGAL_START = re.compile(
    r'^\s*('
    r'@prefix\b'          # 前缀声明
    r'|@base\b'
    r'|#.*'               # 注释
    r'|<[^>]+>'           # IRI
    r'|[A-Za-z_][\w-]*:.*' # prefix:local
    r'|\['                # blank node
    r'|_:\w+'             # labeled blank node
    r')'
)


def classify_block(block: str) -> bool:
    """返回 True 表示该块合法主语，False 表示字面量主语（需丢弃）。"""
    for line in block.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue  # 跳过空行与注释，找真正的主语行
        return bool(LEGAL_START.match(line))
    return True  # 全空块保留


def main():
    text = SRC.read_text(encoding="utf-8")
    # 按一个或多个空行分块（保留前缀声明块在最前）
    blocks = re.split(r'\n\s*\n', text)

    kept, dropped = [], []
    for b in blocks:
        if classify_block(b):
            kept.append(b)
        else:
            dropped.append(b)

    out = "\n\n".join(kept) + "\n"
    DST.write_text(out, encoding="utf-8")

    print(f"源文件: {SRC.relative_to(ROOT)}  ({len(text):,} B)")
    print(f"生成:   {DST.relative_to(ROOT)}  ({len(out):,} B)")
    print(f"块统计: 保留 {len(kept)} / 丢弃 {len(dropped)}（非法字面量主语）")
    if dropped:
        print("丢弃样例:")
        for b in dropped[:3]:
            first = next((l for l in b.splitlines() if l.strip()), "")
            print(f"  - {first.strip()[:70]}")


if __name__ == "__main__":
    main()
