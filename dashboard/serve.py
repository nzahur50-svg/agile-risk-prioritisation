"""Serve the project locally for testing, with caching turned off.

    python3 dashboard/serve.py [port]

It opens the dashboard in your browser by itself. Add "noopen" to stop it doing that.
The window then stays busy: a server does not finish, so no prompt comes back until
you stop it with Ctrl-C.

Two notes on why this exists rather than a plain `python3 -m http.server`:
  * Browsers hold on to model.js and jira-import.js hard enough that a local edit
    can look as if it had no effect. This server tells them not to cache.
  * It serves the whole project folder, not just dashboard/, so the Browse the data
    tab can read data/project_risk_raw_dataset.csv.
"""
import sys, os, http.server, threading, webbrowser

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


args = sys.argv[1:]
port = next((int(a) for a in args if a.isdigit()), 8765)
os.chdir(ROOT)
url = f"http://localhost:{port}/dashboard/"
print(f"dashboard on {url}")
print("opening it in your browser; this window keeps the server running, so it will")
print("not come back to a prompt. Press Ctrl-C (or the bin icon) to stop it.")

# Open the browser a moment after the server starts accepting connections.
# Pass "noopen" as the second argument to skip it.
if "noopen" not in args:
    threading.Timer(0.5, lambda: webbrowser.open(url)).start()

try:
    http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
except KeyboardInterrupt:
    print("\nserver stopped")
