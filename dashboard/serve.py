"""Serve the project locally for testing, with caching turned off.

    python3 dashboard/serve.py [port]

Then open http://localhost:8766 — it redirects to the dashboard.

Two notes on why this exists rather than a plain `python3 -m http.server`:
  * Browsers hold on to model.js and jira-import.js hard enough that a local edit
    can look as if it had no effect. This server tells them not to cache.
  * It serves the whole project folder, not just dashboard/, so the Browse the data
    tab can read data/project_risk_raw_dataset.csv.
"""
import sys, os, http.server

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)          # the project folder


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store, max-age=0")
        super().end_headers()

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self.send_response(302)
            self.send_header("Location", "/dashboard/")
            self.end_headers()
            return
        super().do_GET()


port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
os.chdir(ROOT)
print(f"dashboard on http://localhost:{port}")
http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
