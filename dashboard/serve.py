"""Serve the dashboard locally for testing, with caching turned off.

    python3 dashboard/serve.py [port]

Browsers hold on to model.js and jira-import.js aggressively, which makes a
local edit look as if it had no effect. This server tells them not to.
"""
import sys, functools, http.server, os

class NoCache(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store, max-age=0")
        super().end_headers()

port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
os.chdir(os.path.dirname(os.path.abspath(__file__)))
print(f"dashboard on http://localhost:{port}")
http.server.ThreadingHTTPServer(("127.0.0.1", port), NoCache).serve_forever()
