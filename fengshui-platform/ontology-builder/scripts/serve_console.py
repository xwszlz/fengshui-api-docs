#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HFSCO 查询控制台 - 本地同源预览服务

为什么需要它：
    静态页面直连 http://127.0.0.1:3030 属于跨域请求。虽然 Fuseki 的 CORS
    过滤器能正确回显 Origin（含 null），但在部分内嵌浏览器 / 沙箱 iframe /
    私网访问策略下仍会被拦成 "Failed to fetch"。
    本服务把页面与 SPARQL 接口放在同一个 origin 下，跨域问题从根上消失。

用法：
    python scripts/serve_console.py            # 默认 127.0.0.1:8765
    python scripts/serve_console.py --port 9000

访问：
    http://127.0.0.1:8765/sparql/console/

路由：
    /                        -> 302 跳转到 /sparql/console/
    /sparql[?query=...]      -> 反向代理到 Fuseki /hfsco/query
    其余                      -> 直接服务 site/ 下的静态文件
"""

import argparse
import sys
import urllib.error
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
CONSOLE_PATH = "/sparql/console/"

FUSEKI_BASE = "http://127.0.0.1:3030"
FUSEKI_QUERY = FUSEKI_BASE + "/hfsco/query"
FUSEKI_DATA = FUSEKI_BASE + "/hfsco/data"


class Handler(SimpleHTTPRequestHandler):
    server_version = "HFSCOConsole/1.0"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(SITE), **kwargs)

    # ---------- 反向代理 ----------
    def _proxy(self, target: str):
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else None

        headers = {"Accept": self.headers.get("Accept", "*/*")}
        ctype = self.headers.get("Content-Type")
        if ctype:
            headers["Content-Type"] = ctype

        req = urllib.request.Request(target, data=body, headers=headers,
                                     method=self.command)
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                payload = resp.read()
                self.send_response(resp.status)
                self.send_header("Content-Type",
                                 resp.headers.get("Content-Type",
                                                  "application/sparql-results+json"))
                self.send_header("Content-Length", str(len(payload)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(payload)
        except urllib.error.HTTPError as exc:
            payload = exc.read()
            self.send_response(exc.code)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
        except Exception as exc:  # noqa: BLE001
            msg = ("Fuseki 不可达：%s\n请确认容器已启动：\n"
                   "  docker compose -f deployment/docker/docker-compose.yml up -d fuseki\n"
                   % exc).encode("utf-8")
            self.send_response(502)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(msg)))
            self.end_headers()
            self.wfile.write(msg)

    def do_GET(self):
        if self.path == "/" or self.path == "":
            self.send_response(302)
            self.send_header("Location", CONSOLE_PATH)
            self.end_headers()
            return
        if self.path.startswith("/sparql?"):
            self._proxy(FUSEKI_QUERY + "?" + self.path.split("?", 1)[1])
            return
        if self.path == "/sparql":
            self._proxy(FUSEKI_QUERY)
            return
        super().do_GET()

    def do_POST(self):
        if self.path.startswith("/sparql"):
            self._proxy(FUSEKI_QUERY)
            return
        if self.path.startswith("/data"):
            self._proxy(FUSEKI_DATA)
            return
        self.send_error(405, "Method Not Allowed")

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, fmt, *args):
        sys.stderr.write("[console] %s - %s\n" % (self.address_string(), fmt % args))


def main():
    parser = argparse.ArgumentParser(description="HFSCO 控制台同源预览服务")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()

    if not (SITE / "sparql" / "console" / "index.html").exists():
        raise SystemExit("缺少 site/sparql/console/index.html，"
                         "请先运行 python scripts/sync_sparql_console.py")

    httpd = ThreadingHTTPServer((args.host, args.port), Handler)
    print("HFSCO 控制台已启动")
    print("  页面：http://%s:%d%s" % (args.host, args.port, CONSOLE_PATH))
    print("  接口：http://%s:%d/sparql  ->  %s" % (args.host, args.port, FUSEKI_QUERY))
    print("  Ctrl+C 停止")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止")
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
