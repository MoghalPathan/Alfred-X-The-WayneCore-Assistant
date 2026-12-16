"""
AlfredX: Embedded Server v2.2 (Secured)
=======================================
- Serves mobile control panel at  GET /
- WebSocket command channel at    WS  /ws (requires token auth handshake)
- Health check at                 GET /status
"""
import asyncio
import hmac
import os
import secrets
import threading
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, JSONResponse
import uvicorn

_HERE = os.path.dirname(os.path.abspath(__file__))
MOBILE_UI_PATH = os.path.join(_HERE, "..", "data", "mobile_ui.html")


def _resolve_auth_token() -> str:
    """Return configured MOBILE_AUTH_TOKEN or generate a strong per-run token."""
    token = os.environ.get("MOBILE_AUTH_TOKEN", "").strip()
    if token:
        return token
    return secrets.token_urlsafe(18)


def build_app(on_command, auth_token: str | None = None):
    expected_token = auth_token or _resolve_auth_token()
    app = FastAPI(title="AlfredX", docs_url=None, redoc_url=None)

    @app.get("/", response_class=HTMLResponse)
    async def mobile_ui():
        """Serve the mobile control panel."""
        try:
            with open(MOBILE_UI_PATH, "r", encoding="utf-8") as f:
                return HTMLResponse(f.read())
        except FileNotFoundError:
            return HTMLResponse(
                "<body style='background:#000;color:#c9a227;font-family:monospace;padding:40px'>"
                "<h2>⚠ Mobile UI not found</h2>"
                "<p>Expected: <code>data/mobile_ui.html</code></p>"
                "</body>"
            )

    @app.get("/status")
    async def status():
        """Minimal health check without sensitive details."""
        return JSONResponse({"status": "online"})

    @app.websocket("/ws")
    async def ws_endpoint(ws: WebSocket):
        await ws.accept()

        # Require {"type": "auth", "token": "..."} as the first frame
        try:
            auth_msg = await asyncio.wait_for(ws.receive_json(), timeout=10.0)
        except (asyncio.TimeoutError, WebSocketDisconnect):
            try:
                await ws.close(code=4001)
            except Exception:
                pass
            return
        except Exception:
            try:
                await ws.close(code=4001)
            except Exception:
                pass
            return

        provided = str(auth_msg.get("token") or "").strip() if isinstance(auth_msg, dict) else ""
        is_auth_msg = isinstance(auth_msg, dict) and auth_msg.get("type") == "auth"
        if not is_auth_msg or not hmac.compare_digest(provided, expected_token):
            await asyncio.sleep(1.5)  # slow down brute-force attempts
            try:
                await ws.send_json({
                    "type": "auth_error",
                    "text": "Authentication failed. Enter the valid AlfredX access token."
                })
                await ws.close(code=4001)
            except Exception:
                pass
            return

        # Welcome handshake only AFTER auth succeeds
        await ws.send_json({
            "type": "connected",
            "text": "Connected to AlfredX, Master. All systems online."
        })
        try:
            while True:
                data = await ws.receive_json()
                text = (data.get("text") or "").strip() if isinstance(data, dict) else ""
                if not text:
                    continue

                reply = await asyncio.get_running_loop().run_in_executor(
                    None, on_command, text
                )
                await ws.send_json({"type": "reply", "text": reply})

        except WebSocketDisconnect:
            pass
        except Exception as e:
            print(f"[Server] WS error: {e}")

    return app, expected_token


def start_embedded_server(on_command, host="127.0.0.1", port=8000):
    """Start embedded server in a background daemon thread."""
    app, token = build_app(on_command)

    def _run():
        uvicorn.run(app, host=host, port=port, log_level="warning")

    t = threading.Thread(target=_run, daemon=True)
    t.start()
    print(f"[Server] ✓ Mobile UI -> http://{host}:{port}")
    if not os.environ.get("MOBILE_AUTH_TOKEN", "").strip():
        print(f"[Server] ✓ Session Access Token: {token}")
    else:
        print("[Server] ✓ Using MOBILE_AUTH_TOKEN from .env")
    return t