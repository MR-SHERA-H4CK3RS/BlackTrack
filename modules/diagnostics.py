import os
import threading
import time
from flask import Flask, jsonify, render_template, request
from werkzeug.serving import make_server
from werkzeug.middleware.proxy_fix import ProxyFix
from pyngrok import ngrok, conf


class DiagnosticsServer:
    """Local Flask diagnostics page exposed through a user-configured ngrok tunnel."""

    def __init__(self, authtoken: str, port: int = 8080):
        self.authtoken = authtoken
        self.port = port
        self.server = None
        self.server_thread = None
        self.tunnel = None
        self.public_url = None
        self.running = False

        self.app = Flask(
            __name__,
            template_folder=os.path.join(os.path.dirname(__file__), "..", "templates"),
        )
        # ngrok forwards the visitor address in X-Forwarded-For.
        # The app is intended to be reachable only through this ngrok tunnel.
        self.app.wsgi_app = ProxyFix(self.app.wsgi_app, x_for=1, x_proto=1, x_host=1)
        self._register_routes()

    def _register_routes(self):
        @self.app.get("/")
        def index():
            return render_template("diagnostic.html")

        @self.app.post("/submit-diagnostics")
        def submit_diagnostics():
            payload = request.get_json(silent=True) or {}
            if payload.get("consent") is not True:
                return jsonify({"ok": False, "error": "Explicit consent is required."}), 400

            # Do not accept a visitor-supplied IP as authoritative.
            visitor_ip = request.remote_addr or "Unavailable"
            user_agent = request.headers.get("User-Agent", "Unavailable")[:400]
            screen = payload.get("screen", {})
            if not isinstance(screen, dict):
                screen = {}

            result = {
                "public_ip": visitor_ip,
                "battery_percent": payload.get("battery_percent"),
                "screen_size": {
                    "width": _safe_int(screen.get("width")),
                    "height": _safe_int(screen.get("height")),
                },
                "browser_type": user_agent,
            }

            print("\n" + "=" * 62, flush=True)
            print(" BLACKTRACK • CONSENTED BROWSER DIAGNOSTICS", flush=True)
            print("=" * 62, flush=True)
            print(f" Public IP       : {result['public_ip']}", flush=True)
            print(f" Battery         : {result['battery_percent'] if result['battery_percent'] is not None else 'Unavailable'}", flush=True)
            print(f" Screen size     : {result['screen_size']['width']} x {result['screen_size']['height']}", flush=True)
            print(f" Browser / UA    : {result['browser_type']}", flush=True)
            print("=" * 62 + "\n", flush=True)

            return jsonify({"ok": True, "message": "Diagnostics received. You may close this page."})

        @self.app.get("/health")
        def health():
            return jsonify({"status": "online"})

    def start(self):
        if self.running:
            return
        if not self.authtoken:
            raise ValueError("An ngrok Authtoken is required.")

        # Configure ngrok without printing or logging the secret.
        conf.get_default().auth_token = self.authtoken
        self.server = make_server("127.0.0.1", self.port, self.app, threaded=True)
        self.server_thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.server_thread.start()

        try:
            self.tunnel = ngrok.connect(self.port, "http")
            self.public_url = self.tunnel.public_url
            self.running = True
        except Exception:
            self.server.shutdown()
            self.server_thread.join(timeout=3)
            self.server = None
            self.server_thread = None
            raise
        finally:
            self.authtoken = None

    def stop(self):
        try:
            if self.tunnel is not None:
                ngrok.disconnect(self.tunnel.public_url)
        except Exception:
            pass
        try:
            ngrok.kill()
        except Exception:
            pass
        if self.server is not None:
            self.server.shutdown()
        if self.server_thread is not None:
            self.server_thread.join(timeout=3)
        self.server = None
        self.server_thread = None
        self.tunnel = None
        self.public_url = None
        self.running = False


def _safe_int(value):
    try:
        number = int(value)
        return max(0, min(number, 20000))
    except (TypeError, ValueError):
        return None
