"""Nilesoft Shell UI: واجهة سهلة لتعديل ثيم قائمة الزر الأيمن في Nilesoft Shell.

يشغّل خادمًا محليًا صغيرًا ويفتح الواجهة في نافذة Edge مستقلة (وضع التطبيق).
لا يحتاج أي حزمة خارجية، فقط Python.

© 2026 Ali Alhumedi - MIT License
"""

import ctypes
import json
import os
import secrets
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import file_dialog  # noqa: E402
import items_check  # noqa: E402
import settings_file  # noqa: E402
import setup_shell  # noqa: E402
import share_file  # noqa: E402
import shell_check  # noqa: E402
import store  # noqa: E402
import theme_file  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
TOKEN = secrets.token_hex(16)
last_ping = time.time()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _json(self, code, obj):
        self._send(code, json.dumps(obj, ensure_ascii=False))

    def _lang(self):
        return "en" if self.headers.get("X-Lang") == "en" else "ar"

    def _allowed(self):
        host = self.headers.get("Host", "")
        return host.startswith("127.0.0.1:") and self.headers.get("X-Token") == TOKEN

    def do_GET(self):
        global last_ping
        if self.path == "/":
            with open(os.path.join(HERE, "index.html"), encoding="utf-8") as f:
                html = f.read()
            for key, value in {"TOKEN": TOKEN, **settings_file.load()}.items():
                html = html.replace(f"__{key.upper()}__", value)
            self._send(200, html, "text/html; charset=utf-8")
        elif self.path == "/icon.png":
            with open(os.path.join(HERE, "assets", "app-256.png"), "rb") as f:
                self._send(200, f.read(), "image/png")
        elif self.path in ("/presets.js", "/catppuccin.js", "/preview.js"):
            with open(os.path.join(HERE, self.path[1:]), encoding="utf-8") as f:
                self._send(200, f.read(), "text/javascript; charset=utf-8")
        elif self.path == "/api/state" and self._allowed():
            self._run(lambda d: {"sections": store.load(), "canUndo": store.can_undo(),
                                 "needed": setup_shell.needed(), "file": theme_file.nss_path(theme_file.NAME)})
        elif self.path.startswith("/api/errors?since=") and self._allowed():
            since = float(self.path.split("=", 1)[1] or 0)
            self._json(200, {"ok": True, "errors": theme_file.recent_errors(since)})
        elif self.path == "/api/ping" and self._allowed():
            last_ping = time.time()
            self._json(200, {"ok": True})
        else:
            self._send(404, "not found", "text/plain")

    def do_POST(self):
        if not self._allowed():
            return self._send(403, "forbidden", "text/plain")
        actions = {
            "/api/save": lambda d: store.save(d["changes"], d.get("revs")),
            "/api/undo": lambda d: store.undo(),
            "/api/restart": lambda d: {"errors": store.reapply()},
            "/api/settings": settings_file.save,
            "/api/items/check": lambda d: {"problems": items_check.check(d["items"])},
            "/api/browse": lambda d: {"path": file_dialog.pick(d["kind"], find_window(), self._lang())},
            "/api/import": lambda d: dict(zip(("sections", "skipped"), share_file.clean(d))),
            "/api/setup/run": lambda d: (setup_shell.run(), {"errors": store.reapply()})[1],
        }
        if self.path not in actions:
            return self._send(404, "not found", "text/plain")
        self._run(actions[self.path])

    def _run(self, fn):
        try:
            length = int(self.headers.get("Content-Length", 0) or 0)
            data = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
            self._json(200, {"ok": True, **fn(data)})
        except theme_file.AppError as e:
            self._json(200, {"ok": False, "error": e.text(self._lang())})
        except Exception as e:  # أي خطأ آخر يُعرض للمستخدم ولا يوقف البرنامج
            prefix = "Unexpected error" if self._lang() == "en" else "خطأ غير متوقع"
            self._json(200, {"ok": False, "error": f"{prefix}: {e}"})


def find_edge():
    for base in (os.environ.get("ProgramFiles(x86)"), os.environ.get("ProgramFiles"),
                 os.environ.get("LOCALAPPDATA")):
        if base:
            p = os.path.join(base, "Microsoft", "Edge", "Application", "msedge.exe")
            if os.path.exists(p):
                return p
    return None


# عنوان النافذة بالعربية أو الإنجليزية حسب لغة الواجهة
WINDOW_TITLES = ("ثيم القائمة", "Menu Theme")


def find_window():
    """يبحث عن نافذة الواجهة المفتوحة ويرجع رقمها، أو None."""
    user32 = ctypes.windll.user32
    found = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    def check(hwnd, _):
        if user32.IsWindowVisible(hwnd):
            buf = ctypes.create_unicode_buffer(256)
            user32.GetWindowTextW(hwnd, buf, 256)
            # Windows قد يضيف علامات اتجاه حول العنوان العربي
            if buf.value.strip("‪‫‬‎‏") in WINDOW_TITLES:
                found.append(hwnd)
                return False
        return True

    user32.EnumWindows(check, 0)
    return found[0] if found else None


def bring_existing_to_front():
    """إن كانت الواجهة مفتوحة نُظهرها بدل فتح نافذة ثانية."""
    user32 = ctypes.windll.user32
    for _ in range(40):  # قد تكون النسخة الأولى ما زالت تفتح نافذتها
        hwnd = find_window()
        if hwnd:
            if user32.IsIconic(hwnd):
                user32.ShowWindow(hwnd, 9)  # SW_RESTORE
            user32.SetForegroundWindow(hwnd)
            return
        time.sleep(0.25)


def main():
    if len(sys.argv) == 3 and sys.argv[1] == shell_check.FLAG:
        shell_check.worker(sys.argv[2])
    # قفل باسم ثابت: تعمل نسخة واحدة فقط من البرنامج
    global _mutex
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateMutexW.restype = ctypes.c_void_p
    _mutex = kernel32.CreateMutexW(None, False, "Local\\NilesoftShellUI-single")
    if ctypes.get_last_error() == 183:  # ERROR_ALREADY_EXISTS
        bring_existing_to_front()
        return

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    threading.Thread(target=server.serve_forever, daemon=True).start()

    if "--no-window" in sys.argv:  # للاختبار: يطبع العنوان ويبقى يعمل
        print(url, TOKEN, flush=True)
        while True:
            time.sleep(1)

    edge = find_edge()
    if edge:
        profile = os.path.join(theme_file.DATA_DIR, "window")
        subprocess.Popen([edge, f"--app={url}", f"--user-data-dir={profile}",
                          "--window-size=1100,820", "--no-first-run",
                          "--no-default-browser-check"])
    else:
        import webbrowser
        webbrowser.open(url)

    # الواجهة ترسل نبضة كل ثانيتين، فإذا أُغلقت النافذة يتوقف البرنامج وحده.
    # Edge يبطئ المؤقتات في النافذة المصغّرة، فما دامت النافذة موجودة لا نتوقف
    global last_ping
    last_ping = time.time() + 20  # مهلة لفتح النافذة أول مرة
    while time.time() - last_ping < 8 or find_window():
        time.sleep(1)
    server.shutdown()


if __name__ == "__main__":
    main()
