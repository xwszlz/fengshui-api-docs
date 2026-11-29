/*
 * HFSCO SPARQL 交互查询控制台
 * ------------------------------------------------------------------
 * 加载方式：mkdocs.yml 的 extra_javascript（全站加载，仅在含控制台容器的页面激活）
 * 设计约束：
 *   1. 只读 —— 拦截 INSERT/DELETE/CLEAR/DROP 等更新关键字，不发送 SPARQL Update
 *   2. 跨域 —— 使用 GET + Accept 头（CORS safelisted），避免触发 OPTIONS 预检
 *   3. 降级 —— 服务未启动 / CORS 失败时给出可直接执行的排查命令
 */
(function () {
  'use strict';

  var ROOT_ID = 'hfsco-sparql-console';
  // 端点策略（优先级由高到低）：
  //   1) window.HFSCO_ENDPOINT —— 部署方在页面头部注入的公开/远程 SPARQL 端点；
  //   2) 同源 /sparql —— 由 scripts/serve_console.py 或生产 nginx 反代到 Fuseki，规避跨域；
  //   3) 直连 127.0.0.1:3030 —— 仅适用于 file:// 或本机静态预览。
  var SAME_ORIGIN_EP = (location.protocol === 'http:' || location.protocol === 'https:')
    ? location.origin + '/sparql'
    : null;
  var DIRECT_ENDPOINT = 'http://127.0.0.1:3030/hfsco/query';
  var CONFIGURED_ENDPOINT = (typeof window !== 'undefined' && window.HFSCO_ENDPOINT)
    ? String(window.HFSCO_ENDPOINT) : null;
  var DEFAULT_ENDPOINT = CONFIGURED_ENDPOINT || SAME_ORIGIN_EP || DIRECT_ENDPOINT;

  var PREFIXES = [
    { key: 'hfsco',    iri: 'http://huyanzhao.org/ontology/hfsco#' },
    { key: 'hfsco-yj', iri: 'http://huyanzhao.org/ontology/hfsco/yijing#' },
    { key: 'hfsco-geo', iri: 'http://huyanzhao.org/ontology/hfsco/geography#' },
    { key: 'hfsco-eco', iri: 'http://huyanzhao.org/ontology/hfsco/ecology#' },
    { key: 'hfsco-act', iri: 'http://huyanzhao.org/ontology/hfsco/actuarial#' },
    { key: 'hfsco-ext', iri: 'http://huyanzhao.org/ontology/hfsco/extension#' },
    { key: 'owl',      iri: 'http://www.w3.org/2002/07/owl#' },
    { key: 'rdf',      iri: 'http://www.w3.org/1999/02/22-rdf-syntax-ns#' },
    { key: 'rdfs',     iri: 'http://www.w3.org/2000/01/rdf-schema#' },
    { key: 'sh',       iri: 'http://www.w3.org/ns/shacl#' },
    { key: 'bfo',      iri: 'http://purl.obolibrary.org/obo/bfo/2.0#' },
    { key: 'xsd',      iri: 'http://www.w3.org/2001/XMLSchema#' }
  ];

  // 模板按"当前 0 实例 TBox"设计，确保每个查询在只有类定义时也能跑出结果
  var TEMPLATES = [
    {
      name: '① 类总数（健康检查）',
      sparql: 'PREFIX owl: <http://www.w3.org/2002/07/owl#>\n' +
              'SELECT (COUNT(DISTINCT ?class) AS ?classCount) WHERE {\n' +
              '  ?class a owl:Class .\n' +
              '}'
    },
    {
      name: '② 核心类层级（前 50）',
      sparql: 'PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>\n' +
              'SELECT ?class ?parent WHERE {\n' +
              '  ?class rdfs:subClassOf ?parent .\n' +
              '}\nLIMIT 50'
    },
    {
      name: '③ 各类命名空间分布',
      sparql: 'PREFIX owl: <http://www.w3.org/2002/07/owl#>\n' +
              'SELECT ?ns (COUNT(DISTINCT ?class) AS ?cnt) WHERE {\n' +
              '  ?class a owl:Class .\n' +
              '  BIND(REPLACE(STR(?class), "^(.*[#/])[^#/]*$", "$1") AS ?ns)\n' +
              '}\nGROUP BY ?ns\nORDER BY DESC(?cnt)'
    },
    {
      name: '④ 带中文标签的类',
      sparql: 'PREFIX owl: <http://www.w3.org/2002/07/owl#>\n' +
              'PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>\n' +
              'SELECT ?class ?label WHERE {\n' +
              '  ?class a owl:Class ; rdfs:label ?label .\n' +
              '}\nLIMIT 50'
    },
    {
      name: '⑤ 对象属性域/范围',
      sparql: 'PREFIX owl: <http://www.w3.org/2002/07/owl#>\n' +
              'PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>\n' +
              'SELECT ?property ?domain ?range WHERE {\n' +
              '  ?property a owl:ObjectProperty .\n' +
              '  OPTIONAL { ?property rdfs:domain ?domain }\n' +
              '  OPTIONAL { ?property rdfs:range ?range }\n' +
              '}\nLIMIT 50'
    },
    {
      name: '⑥ SHACL Shape 计数（通常 0，shape 独立未并入本体）',
      sparql: 'PREFIX sh: <http://www.w3.org/ns/shacl#>\n' +
              'SELECT (COUNT(DISTINCT ?shape) AS ?shapeCount) WHERE {\n' +
              '  ?shape a sh:NodeShape .\n' +
              '}'
    },
    {
      name: '⑦ 端点健康自检（多类型计数）',
      sparql: 'SELECT ?type (COUNT(DISTINCT ?s) AS ?cnt) WHERE {\n' +
              '  ?s a ?type .\n' +
              '}\nGROUP BY ?type\nORDER BY DESC(?cnt)\nLIMIT 30'
    },
    {
      name: '⑧ 自定义（清空重写）',
      sparql: ''
    }
  ];

  // 覆盖 INSERT DATA { / DELETE WHERE { / CLEAR GRAPH <...> / WITH <...> 等主要 Update 形式
  var UPDATE_RE = /\b(INSERT|DELETE|CLEAR|DROP|CREATE|COPY|MOVE|ADD|LOAD)\b\s*(?:DATA|WHERE|GRAPH|SILENT)?\s*(?:\{|<)|\bWITH\s+<|\bUSING\s+<[^>]*>\s+(?:INSERT|DELETE)\b/i;

  function $(id) { return document.getElementById(id); }

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined && text !== null) n.textContent = String(text);
    return n;
  }

  function setStatus(kind, msg) {
    var box = $('hc-status');
    if (!box) return;
    box.className = 'hc-status hc-status--' + kind;
    box.textContent = msg;
  }

  function shortUri(uri) {
    var s = String(uri);
    var hash = s.lastIndexOf('#');
    var slash = s.lastIndexOf('/');
    var cut = Math.max(hash, slash);
    return cut >= 0 && cut < s.length - 1 ? s.slice(cut + 1) : s;
  }

  // 全部用 textContent 渲染，杜绝结果值里的 HTML 注入
  function valueNode(binding) {
    var span = el('span', 'hc-val');
    if (!binding) { span.textContent = '—'; return span; }

    if (binding.type === 'uri' || binding.type === 'bnode') {
      var a = el('span', 'hc-uri' + (binding.type === 'bnode' ? ' hc-bnode' : ''), shortUri(binding.value));
      a.title = binding.value;
      span.appendChild(a);
    } else {
      span.textContent = binding.value;
      if (binding['xml:lang']) {
        span.appendChild(el('span', 'hc-meta', ' @' + binding['xml:lang']));
      } else if (binding.datatype && binding.datatype.indexOf('xsd:') === -1) {
        span.appendChild(el('span', 'hc-meta', ' ^^' + shortUri(binding.datatype)));
      }
    }
    return span;
  }

  function renderResult(data, elapsed) {
    var host = $('hc-results');
    host.textContent = '';

    if (data && typeof data.boolean === 'boolean') {
      host.appendChild(el('div', 'hc-ask', 'ASK 结果：' + (data.boolean ? 'true ✓' : 'false ✗')));
      setStatus('ok', '查询成功 · ASK · 耗时 ' + elapsed + ' ms');
      return;
    }

    var vars = (data && data.head && data.head.vars) || [];
    var rows = (data && data.results && data.results.bindings) || [];

    if (!vars.length) {
      host.appendChild(el('div', 'hc-empty', '查询成功，但返回结果中没有变量。'));
      setStatus('ok', '查询成功 · 0 变量 · 耗时 ' + elapsed + ' ms');
      return;
    }

    var table = el('table', 'hc-table');
    var thead = el('thead');
    var htr = el('tr');
    vars.forEach(function (v) { htr.appendChild(el('th', '', v)); });
    htr.appendChild(el('th', 'hc-idx', '#'));
    thead.appendChild(htr);
    table.appendChild(thead);

    var tbody = el('tbody');
    rows.forEach(function (row, i) {
      var tr = el('tr');
      vars.forEach(function (v) {
        var td = el('td');
        td.appendChild(valueNode(row[v]));
        tr.appendChild(td);
      });
      tr.appendChild(el('td', 'hc-idx', i + 1));
      tbody.appendChild(tr);
    });
    table.appendChild(tbody);
    host.appendChild(table);

    if (!rows.length) {
      host.appendChild(el('div', 'hc-empty',
        '返回 0 行。若查询的是实例数据，请注意：当前本体仍是 0 实例 TBox 骨架（4,065 三元组全是类定义）。'));
    }

    setStatus(rows.length ? 'ok' : 'warn',
      '查询成功 · ' + rows.length + ' 行 · ' + vars.length + ' 列 · 耗时 ' + elapsed + ' ms');
  }

  function renderFailure(err, statusCode, bodyText) {
    var host = $('hc-results');
    host.textContent = '';

    var box = el('div', 'hc-error');
    var title = statusCode
      ? '端点返回 HTTP ' + statusCode
      : '无法连接到 Fuseki 端点';
    box.appendChild(el('div', 'hc-error-title', title));

    if (bodyText) {
      box.appendChild(el('pre', 'hc-error-body', bodyText.slice(0, 600)));
    }

    var why = statusCode === 401
      ? '查询端点被鉴权规则拦截，请检查 fuseki-data/shiro.ini 的 authcBasic 配置。'
      : '按以下顺序排查（最常见的第 1 条）：';
    box.appendChild(el('p', '', why));

    var ol = el('ol', 'hc-error-steps');
    [
      '服务是否启动？在项目根目录执行：docker compose -f deployment/docker/docker-compose.yml up -d fuseki',
      'P0 加固后 Fuseki 只绑定 127.0.0.1，请用 127.0.0.1 而非 localhost（localhost 可能被解析成 ::1）。',
      '若浏览器控制台提示 CORS，点下方「复制 curl 命令」在终端执行，可绕过浏览器跨域限制。',
      '确认本体已灌入：curl -G --data-urlencode "query=SELECT (COUNT(*) AS ?c) WHERE {?s ?p ?o}" http://127.0.0.1:3030/hfsco/query'
    ].forEach(function (t) { ol.appendChild(el('li', '', t)); });
    box.appendChild(ol);

    host.appendChild(box);
    setStatus('err', '查询失败' + (statusCode ? '（HTTP ' + statusCode + '）' : '') + (err ? ' · ' + err : ''));
  }

  function insertPrefix(key) {
    var ta = $('hc-query');
    var found = null;
    for (var i = 0; i < PREFIXES.length; i++) {
      if (PREFIXES[i].key === key) { found = PREFIXES[i]; break; }
    }
    if (!found || !ta) return;
    var line = 'PREFIX ' + found.key + ': <' + found.iri + '>\n';
    var start = ta.selectionStart != null ? ta.selectionStart : ta.value.length;
    var end = ta.selectionEnd != null ? ta.selectionEnd : start;
    ta.value = ta.value.slice(0, start) + line + ta.value.slice(end);
    var pos = start + line.length;
    ta.focus();
    if (ta.setSelectionRange) ta.setSelectionRange(pos, pos);
  }

  function curlCommand() {
    var ep = ($('hc-endpoint') || {}).value || DEFAULT_ENDPOINT;
    var q = ($('hc-query') || {}).value || '';
    return 'curl -G -H "Accept: application/sparql-results+json" \\\n' +
           '  --data-urlencode "query=' + q.replace(/"/g, '\\"') + '" \\\n' +
           '  "' + ep + '"';
  }

  function copyText(text, btn) {
    var done = function () {
      var old = btn.textContent;
      btn.textContent = '已复制 ✓';
      setTimeout(function () { btn.textContent = old; }, 1500);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done, function () { fallback(); });
    } else { fallback(); }

    function fallback() {
      var ta = el('textarea');
      ta.value = text;
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      try { document.execCommand('copy'); done(); } catch (e) { /* 忽略 */ }
      document.body.removeChild(ta);
    }
  }

  function exportCsv() {
    var table = $('hc-results').querySelector('table.hc-table');
    if (!table) { setStatus('warn', '当前没有可导出的表格结果'); return; }
    var lines = [];
    table.querySelectorAll('tr').forEach(function (tr) {
      var cells = [];
      tr.querySelectorAll('th,td').forEach(function (cell) {
        if (cell.classList.contains('hc-idx')) return;
        var t = cell.querySelector('.hc-uri') ? cell.querySelector('.hc-uri').title : cell.textContent;
        cells.push('"' + String(t).replace(/"/g, '""') + '"');
      });
      lines.push(cells.join(','));
    });
    var blob = new Blob(['\ufeff' + lines.join('\n')], { type: 'text/csv;charset=utf-8' });
    var url = URL.createObjectURL(blob);
    var a = el('a');
    a.href = url;
    a.download = 'hfsco-sparql-result.csv';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  }

  function runQuery() {
    var ep = ($('hc-endpoint').value || '').trim();
    var q = $('hc-query').value.trim();

    if (!ep) { setStatus('err', '请先填写 SPARQL 端点地址'); return; }
    if (!q) { setStatus('err', '查询语句为空'); return; }
    if (UPDATE_RE.test(q)) {
      setStatus('err', '这是只读控制台：已拦截含更新操作的查询，请改用 SELECT / ASK');
      return;
    }
    if (!/\b(SELECT|ASK)\b/i.test(q)) {
      setStatus('warn', '仅支持 SELECT / ASK。CONSTRUCT / DESCRIBE 请改用命令行。');
      return;
    }

    var url = ep + (ep.indexOf('?') >= 0 ? '&' : '?') +
              'query=' + encodeURIComponent(q) + '&format=json';

    var btn = $('hc-run');
    btn.disabled = true;
    btn.textContent = '查询中…';
    setStatus('busy', '正在连接 ' + ep + ' …');
    var t0 = performance.now();

    fetch(url, { headers: { 'Accept': 'application/sparql-results+json' } })
      .then(function (res) {
        if (!res.ok) {
          return res.text().then(function (txt) {
            throw new Error('HTTP ' + res.status + ': ' + txt.slice(0, 200));
          });
        }
        return res.json();
      })
      .then(function (data) {
        renderResult(data, Math.round(performance.now() - t0));
      })
      .catch(function (err) {
        var msg = String(err && err.message || err);
        var code = /HTTP (\d+)/.exec(msg);
        renderFailure(msg, code ? parseInt(code[1], 10) : 0, null);
      })
      .finally(function () {
        btn.disabled = false;
        btn.textContent = '执行查询 ▶';
      });
  }

  function init() {
    var root = $(ROOT_ID);
    if (!root) return; // 非控制台页面安静退出

    var ep = $('hc-endpoint');
    // HTML 里写死的直连地址会被同源地址覆盖，避免预览环境下跨域失败
    if (ep) ep.value = DEFAULT_ENDPOINT;

    var sel = $('hc-template');
    if (sel) {
      TEMPLATES.forEach(function (t, i) {
        var o = el('option', '', t.name);
        o.value = String(i);
        sel.appendChild(o);
      });
      sel.addEventListener('change', function () {
        var t = TEMPLATES[parseInt(sel.value, 10)];
        if (t) $('hc-query').value = t.sparql;
      });
      $('hc-query').value = TEMPLATES[0].sparql;
    }

    var prefixes = $('hc-prefixes');
    if (prefixes) {
      PREFIXES.forEach(function (p) {
        var b = el('button', 'hc-chip', p.key);
        b.type = 'button';
        b.title = p.iri;
        b.addEventListener('click', function () { insertPrefix(p.key); });
        prefixes.appendChild(b);
      });
    }

    $('hc-run').addEventListener('click', runQuery);
    $('hc-copy').addEventListener('click', function () { copyText(curlCommand(), this); });
    $('hc-csv').addEventListener('click', exportCsv);

    $('hc-query').addEventListener('keydown', function (e) {
      if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') { e.preventDefault(); runQuery(); }
    });

    setStatus('idle', '就绪 · 端点 ' + (ep ? ep.value : DEFAULT_ENDPOINT) + ' · Ctrl+Enter 执行');
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
