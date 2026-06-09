from __future__ import annotations

from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from ibanker_ai.digest import build_digest
from ibanker_ai.query import answer_question
from ibanker_ai.storage import ResearchStore


def render_home(documents_count: int, digest_count: int) -> str:
    return _page(
        "ibanker-ai",
        f"""
        <section>
          <h2>状态</h2>
          <p>资料数量：{documents_count}</p>
          <p>简报条目：{digest_count}</p>
        </section>
        <section>
          <h2>问答</h2>
          <form action="/ask" method="get">
            <input name="q" placeholder="输入问题，例如：最近哪些人提到了机器人？" />
            <button type="submit">提问</button>
          </form>
        </section>
        <section>
          <h2>入口</h2>
          <p><a href="/digest">查看每日简报</a></p>
        </section>
        """,
    )


def render_answer(store: ResearchStore, question: str) -> str:
    answer = answer_question(store, question)
    citations = "".join(
        f"<li><strong>{escape(c.title)}</strong> [{escape(c.locator)}] {escape(c.snippet)}</li>"
        for c in answer.citations
    )
    return _page(
        "问答结果",
        f"""
        <p><a href="/">返回首页</a></p>
        <h2>{escape(question)}</h2>
        <pre>{escape(answer.text)}</pre>
        <h3>引用来源</h3>
        <ul>{citations}</ul>
        """,
    )


def render_digest(store: ResearchStore) -> str:
    items = build_digest(store)
    if not items:
        body = "<p>没有生成简报条目。请先导入材料。</p>"
    else:
        body = "".join(
            f"""
            <article>
              <h2>{escape(item.title)}</h2>
              <p>分类：{escape(item.category)} · 优先级：{item.priority}</p>
              <p>{escape(item.reason)}</p>
              <ul>
                {''.join(f'<li>{escape(c.title)}：{escape(c.snippet)}</li>' for c in item.citations)}
              </ul>
            </article>
            """
            for item in items
        )
    return _page("每日简报", f'<p><a href="/">返回首页</a></p>{body}')


def serve(store: ResearchStore, host: str = "127.0.0.1", port: int = 8765) -> None:
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:  # noqa: N802 - stdlib method name
            parsed = urlparse(self.path)
            if parsed.path == "/":
                body = render_home(len(store.list_documents()), len(build_digest(store)))
            elif parsed.path == "/ask":
                question = parse_qs(parsed.query).get("q", [""])[0]
                body = render_answer(store, question)
            elif parsed.path == "/digest":
                body = render_digest(store)
            else:
                self.send_error(404)
                return

            encoded = body.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)

    server = ThreadingHTTPServer((host, port), Handler)
    print(f"ibanker-ai web running at http://{host}:{port}")
    server.serve_forever()


def _page(title: str, body: str) -> str:
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{escape(title)}</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; margin: 32px; max-width: 960px; line-height: 1.6; }}
    input {{ width: min(720px, 100%); padding: 8px; }}
    button {{ padding: 8px 12px; }}
    pre {{ white-space: pre-wrap; background: #f6f8fa; padding: 12px; }}
    article {{ border-top: 1px solid #ddd; padding: 16px 0; }}
  </style>
</head>
<body>
  <h1>{escape(title)}</h1>
  {body}
</body>
</html>"""
