#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
同步 SPARQL 查询控制台到已构建的静态站 site/

背景：本机没有可用的 MkDocs 环境，改完 docs_src/ 源文件后无法重新 build。
本脚本把增量功能（extra.js / extra.css / 控制台页面）同步到 site/。

v2 变更（2026-11-28）：生成**自包含单文件**页面。
原因：预览面板把页面挂在 /static-html/<hash>/ 下，MkDocs 的 ../../assets/... 相对路径
全部 404，导致样式与脚本双双丢失、控制台空白无响应。改为把 extra.css 与 extra.js
直接内联进 HTML，页面不再依赖任何外部资源。

用法：
    python scripts/sync_sparql_console.py

输出：
    site/javascripts/extra.js          （保留，供真实 MkDocs 部署使用）
    site/stylesheets/extra.css         （保留，同上）
    site/sparql/console/index.html     （自包含单文件，可直接双击/预览）
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs_src"
SITE = ROOT / "site"

SRC_JS = DOCS / "javascripts" / "extra.js"
SRC_CSS = DOCS / "stylesheets" / "extra.css"
SRC_MD = DOCS / "sparql" / "console.md"

DST_JS = SITE / "javascripts" / "extra.js"
DST_CSS = SITE / "stylesheets" / "extra.css"
DST_PAGE = SITE / "sparql" / "console" / "index.html"

BASE_STYLE = """    * { box-sizing: border-box; }
    body { margin: 0; background: #fff; color: #1c2b2d; font-family: "Noto Sans SC", -apple-system, "Segoe UI", sans-serif; line-height: 1.6; }
    [data-md-color-scheme="slate"] body { background: #1e2224; color: #e3ebec; }
    .page-wrap { max-width: 1000px; margin: 0 auto; padding: 1.6rem 1.4rem 3rem; }
    .page-head { display: flex; align-items: center; gap: 1rem; border-bottom: 1px solid #d5dedf; padding-bottom: .8rem; margin-bottom: 1rem; }
    .page-head h1 { margin: 0; font-size: 1.6rem; }
    .theme-btn { margin-left: auto; padding: .35rem .7rem; border: 1px solid #d5dedf; border-radius: 6px; background: transparent; color: inherit; cursor: pointer; font-size: .8rem; }
    .note { border-left: 4px solid #00897b; background: #e0f2f1; padding: .7rem .9rem; border-radius: 4px; font-size: .88rem; margin: 1rem 0; }
    [data-md-color-scheme="slate"] .note { background: #23413f; color: #c8e6e2; }
    pre.cmd { background: #263238; color: #e6f0ef; padding: .8rem 1rem; border-radius: 6px; overflow-x: auto; font-size: .8rem; line-height: 1.6; }
    h2 { font-size: 1.2rem; margin-top: 2rem; border-bottom: 1px solid #d5dedf; padding-bottom: .3rem; }
    a { color: #00897b; }"""

PAGE_TEMPLATE = """<!doctype html>
<html lang="zh" data-md-color-scheme="default" data-md-color-primary="teal" data-md-color-accent="amber">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="generator" content="HFSCO sync_sparql_console.py (self-contained)">
  <title>SPARQL 交互查询台 - HFSCO</title>
  <style>
__BASE_STYLE__

/* ---- extra.css 内联 ---- */
__EXTRA_CSS__
  </style>
</head>
<body>
  <div class="page-wrap">
    <div class="page-head">
      <h1>SPARQL 交互查询台</h1>
      <button class="theme-btn" id="hc-theme" type="button">切换深浅色</button>
    </div>

    <div class="note">
      <strong>只读控制台</strong> — 只发送 SELECT / ASK 查询，INSERT / DELETE / CLEAR / DROP 等更新操作已被前端拦截。
      修改本体请走命令行 curl 流程。
    </div>

__CONSOLE_HTML__

    <h2>先决条件</h2>
    <p>控制台是纯静态页面，数据需先启动 Fuseki 并灌入本体。<strong>当前已灌好（2,923 条三元组），可直接查询。</strong></p>
<pre class="cmd"># 0. 生成可加载版 TTL（原文件含 584 处字面量做主语，Jena 会拒绝）
python scripts/make_loadable_ttl.py

# 1. 启动 Fuseki
docker compose -f deployment/docker/docker-compose.yml up -d fuseki

# 2. 灌入本体（P0 加固后写端点需 Basic Auth，口令见 fuseki-data/shiro.ini）
curl -u "admin:&lt;你的强口令&gt;" -X POST -H "Content-Type: text/turtle"   --data-binary @data/processed/ontology_merged_loadable.ttl   http://127.0.0.1:3030/hfsco/data

# 3. 验证（当前应为 2923）
curl -G --data-urlencode "query=SELECT (COUNT(*) AS ?c) WHERE {?s ?p ?o}"   http://127.0.0.1:3030/hfsco/query</pre>
    <div class="note">
      当前本体是 <strong>0.1.0 的 TBox 骨架</strong>（127 类 / 0 实例）。查实例返回 0 行属正常；
      模板 ①②③④⑤⑦ 针对类定义设计，能正常返回结果。
    </div>

    <h2>排错提示</h2>
    <p>端点优先级：<code>window.HFSCO_ENDPOINT</code>（部署方注入）→ 同源 <code>/sparql</code> → 本机
    <code>http://127.0.0.1:3030/hfsco/query</code>。公网部署请在页面头部注入
    <code>&lt;script&gt;window.HFSCO_ENDPOINT='https://你的域名/sparql'&lt;/script&gt;</code>，或用 nginx 反代 <code>/sparql</code>。
    P0 加固后 Fuseki 只监听本地回环，请用 <code>127.0.0.1</code> 而非 <code>localhost</code>（后者可能被解析成 <code>::1</code>）。
    若浏览器报 CORS，点「复制 curl 命令」在终端执行即可绕过浏览器同源策略。</p>
  </div>

  <script>
__EXTRA_JS__
  </script>
  <script>
  (function () {
    var root = document.documentElement;
    try {
      if (localStorage.getItem('hfsco-theme') === 'slate') root.setAttribute('data-md-color-scheme', 'slate');
    } catch (e) {}
    var btn = document.getElementById('hc-theme');
    if (btn) {
      btn.addEventListener('click', function () {
        var next = root.getAttribute('data-md-color-scheme') === 'slate' ? 'default' : 'slate';
        root.setAttribute('data-md-color-scheme', next);
        try { localStorage.setItem('hfsco-theme', next); } catch (e) {}
      });
    }
  })();
  </script>
</body>
</html>
"""


def extract_console_html(md_text: str) -> str:
    """从 console.md 的 CONSOLE:BEGIN / END 标记间提取控制台 HTML。"""
    m = re.search(r"<!--\s*CONSOLE:BEGIN\s*-->(.*?)<!--\s*CONSOLE:END\s*-->",
                  md_text, re.DOTALL)
    if not m:
        raise RuntimeError("console.md 缺少 CONSOLE:BEGIN / CONSOLE:END 标记")
    return m.group(1).strip()


def build_page(console_html: str, extra_css: str, extra_js: str) -> str:
    # 内联 JS 若含 </script 会被浏览器提前截断，转义掉
    safe_js = extra_js.replace("</script", "<\\/script")
    page = PAGE_TEMPLATE
    page = page.replace("__BASE_STYLE__", BASE_STYLE)
    page = page.replace("__EXTRA_CSS__", extra_css)
    page = page.replace("__CONSOLE_HTML__", console_html)
    page = page.replace("__EXTRA_JS__", safe_js)
    return page


def main():
    for src in (SRC_JS, SRC_CSS, SRC_MD):
        if not src.exists():
            raise SystemExit(f"缺少源文件：{src}")

    extra_js_bytes = SRC_JS.read_bytes()
    extra_css_bytes = SRC_CSS.read_bytes()
    extra_js = extra_js_bytes.decode("utf-8")
    extra_css = extra_css_bytes.decode("utf-8")
    console_html = extract_console_html(SRC_MD.read_text(encoding="utf-8"))

    DST_JS.parent.mkdir(parents=True, exist_ok=True)
    DST_CSS.parent.mkdir(parents=True, exist_ok=True)
    DST_PAGE.parent.mkdir(parents=True, exist_ok=True)

    # 用 write_bytes 保留源文件原始字节，避免 Python 写入时把 LF 转成 CRLF
    DST_JS.write_bytes(extra_js_bytes)
    DST_CSS.write_bytes(extra_css_bytes)
    DST_PAGE.write_text(build_page(console_html, extra_css, extra_js), encoding="utf-8")

    print("同步完成（自包含单文件，无外部依赖）：")
    for p in (DST_JS, DST_CSS, DST_PAGE):
        print(f"  {p.relative_to(ROOT)}  ({p.stat().st_size} B)")
    print(f"  内联：extra.css {len(extra_css)} B + extra.js {len(extra_js)} B")


if __name__ == "__main__":
    main()
