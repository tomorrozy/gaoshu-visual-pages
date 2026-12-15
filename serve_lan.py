#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""高数可视化网页 · 局域网静态服务器

用法（在项目目录里双击“启动局域网访问.bat”即可）：
    python serve_lan.py --port 8765

启动后：
  * 本机访问 http://127.0.0.1:8765/
  * 同一 Wi-Fi 下的手机 / 平板 / 电脑访问 http://<本机局域网IP>:8765/
  * 自动生成“局域网网址清单.txt / .md”（86 个独立页面）
"""
import argparse
import html
import http.server
import os
import posixpath
import re
import socket
import sys
from urllib.parse import quote, unquote

ROOT = os.path.dirname(os.path.abspath(__file__))
HOSTNAME = socket.gethostname()
STANDALONE = set()
for _f in os.listdir(ROOT):
    if _f.endswith("-standalone.html"):
        STANDALONE.add("/" + _f)


def lan_ip():
    """取本机在局域网中的 IPv4 地址（不实际发包）。"""
    candidates = []
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(("8.8.8.8", 80))
            candidates.append(s.getsockname()[0])
        finally:
            s.close()
    except Exception:
        pass
    try:
        for ip in socket.gethostbyname_ex(HOSTNAME)[2]:
            candidates.append(ip)
    except Exception:
        pass
    for ip in candidates:
        if ip and not ip.startswith("127.") and not ip.startswith("169.254."):
            return ip
    return "127.0.0.1"


def page_list():
    """读取 86 个页面清单（保留顺序与标题）。没有清单时退回扫描。"""
    listing = os.path.join(ROOT, "86个页面网址清单.txt")
    rows = []
    if os.path.exists(listing):
        for line in open(listing, encoding="utf-8"):
            line = line.rstrip("\n").rstrip("\r")
            if not line or line.startswith("#"):
                continue
            parts = line.split("\t")
            rel = parts[0].strip().replace("\\", "/")
            title = parts[1].strip() if len(parts) > 1 else ""
            if os.path.exists(os.path.join(ROOT, rel)):
                rows.append((rel, title))
    if not rows:
        for dirpath, dirnames, filenames in os.walk(ROOT):
            for fn in filenames:
                if fn.lower().endswith(".html"):
                    rel = os.path.relpath(os.path.join(dirpath, fn), ROOT).replace("\\", "/")
                    rows.append((rel, ""))
        rows.sort()
    return rows


def write_url_lists(ip, port):
    base = "http://%s:%d/" % (ip, port)
    rows = page_list()
    txt = []
    md = ["# 局域网访问网址（86 个独立页面）", "",
          "> 与电脑连同一个 Wi-Fi 的设备，可以在浏览器里打开下面的网址。",
          "> 电脑 IP 或端口变化后，重新运行“启动局域网访问.bat”会自动更新本清单。", "",
          "| # | 网址 | 页面 |", "|---|---|---|"]
    for i, (rel, title) in enumerate(rows, 1):
        url = base + quote(rel)
        txt.append("%d\t%s\t%s" % (i, url, title))
        md.append("| %d | [%s](%s) | %s |" % (i, url, url, title))
    open(os.path.join(ROOT, "局域网网址清单.txt"), "w", encoding="utf-8", newline="\r\n").write("\n".join(txt) + "\n")
    open(os.path.join(ROOT, "局域网网址清单.md"), "w", encoding="utf-8", newline="\r\n").write("\n".join(md) + "\n")
    open(os.path.join(ROOT, "局域网访问地址.txt"), "w", encoding="utf-8", newline="\r\n").write(
        "高数可视化网页 · 当前局域网访问地址\n"
        "\n"
        "手机 / 平板 / 其他电脑（需与电脑连同一个 Wi-Fi）：\n"
        "%s\n"
        "\n"
        "全部 86 个页面的网址列表：\n"
        "%surls\n"
        "\n"
        "说明：电脑 IP 变化后，重新运行“启动局域网访问.bat”即可自动更新本文件。\n" % (base, base)
    )
    return len(rows)


def urls_html(base):
    rows = page_list()
    items = []
    for i, (rel, title) in enumerate(rows, 1):
        url = base + quote(rel)
        items.append('<li><a href="%s">%s</a> <span>%s</span></li>' % (html.escape(url), html.escape(title), html.escape(rel)))
    return """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>局域网全部页面 · %d 个网址</title>
<style>
  body{margin:0;background:#f5f7fa;color:#1c2430;font:15px/1.65 -apple-system,"Microsoft YaHei","PingFang SC",sans-serif}
  header{padding:16px 18px;background:#fff;border-bottom:1px solid #dde3ea}
  h1{margin:0 0 4px;font-size:19px} p{margin:0;color:#5a6879;font-size:13.5px}
  main{max-width:900px;margin:0 auto;padding:14px}
  ol{margin:0;padding-left:22px} li{padding:5px 0;border-bottom:1px solid #eef2f7}
  a{color:#1f77b4;text-decoration:none;word-break:break-all} a:hover{text-decoration:underline}
  li span{display:block;color:#7d8a99;font-size:12px}
</style></head><body>
<header><h1>局域网全部页面</h1>
<p>共 %d 个独立网址 · 本机地址 %s · 与电脑连同一 Wi-Fi 即可打开</p></header>
<main><ol>%s</ol></main></body></html>""" % (len(rows), len(rows), html.escape(base), "".join(items))


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def guess_type(self, path):
        typ = super().guess_type(path)
        if typ == "text/html":
            return "text/html; charset=utf-8"
        return typ

    def _base_url(self):
        host = self.headers.get("Host") or ("127.0.0.1:%d" % self.server.server_port)
        return "http://" + host.rstrip("/")

    @staticmethod
    def _allowed(path):
        """公网/局域网只暴露 86 个页面本身，不暴露脚本、说明和目录列表。"""
        p = posixpath.normpath(unquote(path))
        if p in ("/", "/index.html", "/urls", "/urls/", "/lan", "/lan/",
                 "/urls.txt", "/lan.txt", "/favicon.ico"):
            return True
        if p in STANDALONE:
            return True
        if re.match(r"^/kp/m[1-6]-\d{2}\.html$", p):
            return True
        return False

    def _guard(self):
        if not self._allowed(self.path.split("?")[0]):
            self.send_error(404, "Not Found")
            return False
        return True

    def do_GET(self):
        if not self._guard():
            return
        path = self.path.split("?")[0]
        if path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        if path in ("/urls", "/urls/", "/lan", "/lan/"):
            body = urls_html(self._base_url() + "/").encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path in ("/urls.txt", "/lan.txt"):
            base = self._base_url() + "/"
            lines = [base + quote(rel) for rel, _ in page_list()]
            body = ("\n".join(lines) + "\n").encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()

    def do_HEAD(self):
        if not self._guard():
            return
        super().do_HEAD()

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        super().end_headers()

    def log_message(self, fmt, *args):
        sys.stdout.write("  %s - %s\n" % (self.address_string(), fmt % args))
        sys.stdout.flush()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--bind", default="0.0.0.0")
    args = ap.parse_args()

    httpd = None
    port = args.port
    for p in range(args.port, args.port + 10):
        try:
            httpd = http.server.ThreadingHTTPServer((args.bind, p), Handler)
            port = p
            break
        except OSError:
            continue
    if httpd is None:
        print("\n启动失败：端口 %d-%d 都被占用，请换一个端口，例如：" % (args.port, args.port + 9))
        print("  python serve_lan.py --port 8780")
        return 1

    ip = lan_ip()
    count = write_url_lists(ip, port)
    base = "http://%s:%d/" % (ip, port)
    print("")
    print("=" * 62)
    print("  高数可视化网页  ·  局域网服务已启动")
    print("=" * 62)
    print("  本机打开：   http://127.0.0.1:%d/" % port)
    print("  其他设备：   %s" % base)
    print("  全部网址：   %surls" % base)
    print("  页面数量：   %d 个独立页面（各自一个网址）" % count)
    print("")
    print("  手机 / 平板请先连接与电脑相同的 Wi-Fi，再打开上面的“其他设备”地址。")
    print("  如果打不开：双击“开放防火墙端口.bat”，或在 Windows 防火墙弹窗里点“允许访问”。")
    print("  网址清单已写入：局域网网址清单.txt / .md")
    print("  保持此窗口打开；按 Ctrl+C 或关闭窗口即停止服务。")
    print("=" * 62)
    print("")
    sys.stdout.flush()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止。")
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
