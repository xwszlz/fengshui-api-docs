# SPARQL 交互查询台

在浏览器里直接向 Fuseki 发送 **SELECT / ASK** 查询，实时查看结果。不需要后端、不需要安装任何插件。

!!! warning "只读控制台"
    本页面只发送查询请求，**不会执行 SPARQL Update**（INSERT / DELETE / CLEAR / DROP 等已被前端拦截）。修改本体请走文档中的 `curl` 命令行流程。

<!-- CONSOLE:BEGIN -->
<div id="hfsco-sparql-console" class="hfsco-console">

<div class="hc-head">
  <strong>🔍 HFSCO 查询控制台</strong>
  <span class="hc-badge">READ ONLY</span>
  <span class="hc-hint">Ctrl + Enter 执行 · 仅 SELECT / ASK</span>
</div>

<div class="hc-bar">
  <div class="hc-field">
    <label for="hc-endpoint">SPARQL 端点</label>
    <input id="hc-endpoint" type="text" value="http://127.0.0.1:3030/hfsco/query" spellcheck="false" />
  </div>
  <div class="hc-field" style="flex: 0 1 230px;">
    <label for="hc-template">查询模板</label>
    <select id="hc-template"></select>
  </div>
  <button id="hc-run" class="hc-btn hc-btn--primary" type="button">执行查询 ▶</button>
  <button id="hc-copy" class="hc-btn" type="button">复制 curl 命令</button>
  <button id="hc-csv" class="hc-btn" type="button">导出 CSV</button>
</div>

<div class="hc-prefixes" id="hc-prefixes"><span>点击插入前缀：</span></div>

<textarea id="hc-query" class="hc-query" spellcheck="false" aria-label="SPARQL 查询语句"></textarea>

<div id="hc-status" class="hc-status">初始化中…</div>
<div id="hc-results" class="hc-results"></div>

<p class="hc-footnote">
  端点优先级：<code>window.HFSCO_ENDPOINT</code>（部署方注入）→ 同源 <code>/sparql</code> → 本机 <code>http://127.0.0.1:3030/hfsco/query</code>。
  公网部署请在页面头部注入 <code>&lt;script&gt;window.HFSCO_ENDPOINT='https://你的域名/sparql'&lt;/script&gt;</code>，或由 nginx 把 <code>/sparql</code> 反代到 Fuseki。
  P0 加固后 Fuseki 只监听本地回环，请用 <code>127.0.0.1</code> 而非 <code>localhost</code>（后者可能被解析为 <code>::1</code>）。
  若浏览器报 CORS，可用「复制 curl 命令」在终端验证 —— 这不是控制台的 bug，而是浏览器同源策略限制。
</p>

</div>
<!-- CONSOLE:END -->

## 先决条件

控制台本身是纯静态页面，**但要拿到数据必须先启动 Fuseki 并灌入本体**：

```bash
# 0. 生成可加载版 TTL（原文件含 584 处字面量做主语，Jena 会直接拒绝）
python scripts/make_loadable_ttl.py

# 1. 启动 Fuseki（在项目根目录执行）
docker compose -f deployment/docker/docker-compose.yml up -d fuseki

# 2. 灌入本体（P0 加固后写端点需 Basic Auth，口令见 deployment/docker/fuseki-data/shiro.ini）
curl -u "admin:<你的强口令>" -X POST -H "Content-Type: text/turtle" \
  --data-binary @data/processed/ontology_merged_loadable.ttl \
  http://127.0.0.1:3030/hfsco/data

# 3. 验证数据已加载（当前应为 2923）
curl -G --data-urlencode "query=SELECT (COUNT(*) AS ?c) WHERE {?s ?p ?o}" \
  http://127.0.0.1:3030/hfsco/query
```

!!! warning "别用原文件直接灌"
    `ontology_merged.ttl` 由上游管线序列化产生，含 584 处非法 Turtle（`true a rdfs:Resource`、
    `"日期" a rdfs:Resource` 等字面量做主语），Jena 会在 line 482 报 `Out of place` 并拒绝整批。
    必须先用 `scripts/make_loadable_ttl.py` 生成清洗版。根因在上游生成脚本，待修。

!!! note "当前数据状态"
    本体仍是 **0.1.0 的 TBox 骨架**（4,065 三元组、127 个类、32 个对象属性、**0 个实例**）。所以「实例类」查询返回 0 行是正常现象；模板①②③④⑤⑦针对类定义设计，能正常返回结果。

## 为什么用 GET 而不是 POST

浏览器跨域（CORS）对 `Content-Type: application/sparql-query` 这类非简单头会先发 `OPTIONS` 预检请求，而当前 Fuseki 配置里**没有显式 CORS 策略**，预检很可能失败。控制台因此使用：

```
GET  <endpoint>?query=<urlencoded>&format=json
Accept: application/sparql-results+json
```

`Accept` 属于 CORS 安全头，不会触发预检，在 Fuseki 默认配置下可直接工作。

## 可用的前缀

点击控制台里的快捷芯片可把 `PREFIX` 声明插入光标位置：

| 前缀 | IRI |
|------|-----|
| `hfsco` | `http://huyanzhao.org/ontology/hfsco#` |
| `hfsco-yj` | `http://huyanzhao.org/ontology/hfsco/yijing#` |
| `hfsco-geo` | `http://huyanzhao.org/ontology/hfsco/geography#` |
| `hfsco-eco` | `http://huyanzhao.org/ontology/hfsco/ecology#` |
| `hfsco-act` | `http://huyanzhao.org/ontology/hfsco/actuarial#` |
| `hfsco-ext` | `http://huyanzhao.org/ontology/hfsco/extension#` |
| `owl` / `rdf` / `rdfs` / `sh` / `bfo` / `xsd` | 标准词表 |

更多可复用查询见 [SPARQL 查询库概览](overview.md)。
