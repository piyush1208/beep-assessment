"""Job feed server. Run: python server.py  then open http://localhost:8000

GET /                         -> the page (index.html)
GET /jobs?city=Pune&q=analyst -> fresher jobs as JSON, newest first
GET /api/jobs                 -> same as /jobs (the path Vercel uses)
"""
import json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs

from jobfeed.feed import load, fresher_feed, filter_jobs

PAGE_PATH = Path(__file__).parent / "index.html"
FEED = fresher_feed(load())  # clean once at start, then only filter


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            self.route()
        except Exception as error:
            self.log_error("request failed: %r", error)
            self.reply(500, "application/json", b'{"error": "server error"}')

    def route(self):
        url = urlsplit(self.path)
        if url.path in ("/jobs", "/api/jobs"):
            query = parse_qs(url.query)
            city = query.get("city", [None])[0]
            role = query.get("q", [None])[0]
            found = filter_jobs(FEED, city=city, role=role)
            self.reply(200, "application/json", json.dumps(found).encode())
        elif url.path in ("/", "/index.html"):
            self.reply(200, "text/html; charset=utf-8", PAGE_PATH.read_bytes())
        else:
            self.reply(404, "application/json", b'{"error": "not found"}')

    def reply(self, status, content_type, body):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    print(f"http://localhost:{port}")
    ThreadingHTTPServer(("", port), Handler).serve_forever()
