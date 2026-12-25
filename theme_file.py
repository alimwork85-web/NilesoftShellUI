"""قراءة وكتابة ملف ثيم Nilesoft Shell (ui-theme.nss) بأمان.

الواجهة لا تكتب إلا ملفها الخاص imports\\ui-theme.nss داخل مجلد Shell
(لحسابك صلاحية كتابة على هذا الملف وحده)، وملفات Shell الأصلية لا تُلمس.
Shell لا يستطيع فتح ملفات الاستيراد من AppData، لذلك يبقى الملف في مجلده.

© 2026 Ali Alhumedi - MIT License
"""

import ctypes
import os
import re
import subprocess
import time
import winreg

APPDATA = os.environ.get("APPDATA", os.path.expanduser("~"))
DATA_DIR = os.path.join(APPDATA, "NilesoftShellUI")
BACKUP_DIR = os.path.join(DATA_DIR, "backups")
NAME = "ui-theme.nss"
IMPORT_LINE = "import 'imports/ui-theme.nss'"
KEEP_BACKUPS = 50

COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?$")
# مفاتيح قيمتها نص بين علامتي تنصيص، والباقي يُكتب كما هو
QUOTED = {("name",), ("font", "name")}


class AppError(Exception):
    def __init__(self, ar, en):
        super().__init__(en)
        self.ar, self.en = ar, en

    def text(self, lang):
        return self.en if lang == "en" else self.ar


def shell_dir():
    """مجلد تثبيت Shell من الريجستري، أو المسار الافتراضي."""
    try:
        # HKLM لا HKEY_CLASSES_ROOT: الثاني يدمج مفاتيح يكتبها أي برنامج عادي، والإعداد يثق بهذا المسار
        key = r"SOFTWARE\Classes\CLSID\{BAE3934B-8A6A-4BFB-81BD-3FC599A1BAF1}\InprocServer32"
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key) as k:
            return os.path.dirname(winreg.QueryValueEx(k, "")[0])
    except OSError:
        return os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "Nilesoft Shell")


def nss_path(name):
    return os.path.join(shell_dir(), "imports", name)


def is_linked():
    """هل يستورد shell.nss ملف الثيم الخاص بالواجهة؟"""
    try:
        with open(os.path.join(shell_dir(), "shell.nss"), encoding="utf-8-sig") as f:
            return IMPORT_LINE in f.read()
    except OSError:
        return False


# ---------- القراءة ----------

def _strip_comments(text):
    out = []
    for line in text.splitlines():
        in_str, i = None, 0
        while i < len(line):
            c = line[i]
            if in_str:
                if c == in_str:
                    in_str = None
            elif c in "'\"":
                in_str = c
            elif line.startswith("//", i):
                line = line[:i]
                break
            i += 1
        out.append(line)
    return "\n".join(out)


TOKEN_RE = re.compile(r'\s*("[^"]*"|\'[^\']*\'|\[|[{}=]|[^\s{}=\[\]]+)')


def _split_list(body):
    """يقسم محتوى [ ... ] على الفواصل العليا فقط، لدعم القوائم المتداخلة."""
    parts, depth, cur = [], 0, ""
    for ch in body:
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        parts.append(cur.strip())
    return parts


def _value(tok):
    if tok[0] in "'\"":
        return tok[1:-1]
    if tok.startswith("["):
        return [_value(t) for t in _split_list(tok[1:-1])]
    if tok in ("true", "false"):
        return tok == "true"
    if re.fullmatch(r"-?\d+", tok):
        return int(tok)
    return tok


def parse(text):
    """يحوّل كتلة theme { ... } إلى قاموس متداخل."""
    src = _strip_comments(text)
    toks, pos = [], 0
    for m in TOKEN_RE.finditer(src):
        if m.start() < pos:
            continue
        tok = m.group(1)
        if tok == "[":  # القائمة كاملة حتى قوسها المقابل، ولو كانت متداخلة
            depth, i = 0, m.start(1)
            while i < len(src):
                depth += {"[": 1, "]": -1}.get(src[i], 0)
                i += 1
                if depth == 0:
                    break
            tok, pos = src[m.start(1):i], i
        toks.append(tok)
    pos = 0

    def block():
        nonlocal pos
        d = {}
        while pos < len(toks) and toks[pos] != "}":
            name = toks[pos]
            if pos + 1 < len(toks) and toks[pos + 1] == "{":
                pos += 2
                d[name] = block()
                pos += 1  # }
            elif pos + 2 < len(toks) and toks[pos + 1] == "=":
                d[name] = _value(toks[pos + 2])
                pos += 3
            else:
                raise AppError("ملف الثيم غير مفهوم.", "The theme file could not be understood.")
        return d

    root = block()
    if "theme" not in root:
        raise AppError("لم أجد كتلة theme في الملف.", "No theme block found in the file.")
    return root["theme"]


# ---------- الكتابة ----------

def _fmt(path, v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, list):
        return "[" + ", ".join(_fmt(path, x) for x in v) + "]"
    s = str(v)
    if path in QUOTED:
        return '"' + s.replace('"', "") + '"'
    if not re.fullmatch(r"[#A-Za-z0-9_.\-]+", s):
        raise AppError(f"قيمة غير صالحة: {s}", f"Invalid value: {s}")
    return s


def _validate(path, v):
    if isinstance(v, str) and v.startswith("#") and not COLOR_RE.match(v):
        raise AppError(f"لون غير صالح: {v}", f"Invalid color: {v}")
    if isinstance(v, list):
        for x in v:
            _validate(path, x)


def _text(theme):
    lines = ["// Generated by Nilesoft Shell UI - edits here are overwritten on save", "theme", "{"]

    def walk(d, path, depth):
        pad = "\t" * depth
        for k, v in d.items():
            if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_\-]*", k):
                raise AppError(f"اسم مفتاح غير صالح: {k}", f"Invalid key: {k}")
            p = path + (k,)
            if isinstance(v, dict):
                lines.append(f"{pad}{k}")
                lines.append(pad + "{")
                walk(v, p, depth + 1)
                lines.append(pad + "}")
            else:
                _validate(p, v)
                lines.append(f"{pad}{k} = {_fmt(p, v)}")

    walk(theme, (), 1)
    lines.append("}")
    return "\n".join(lines) + "\n"


def build(theme):
    text = _text(theme)
    if parse(text) != parse(_text(parse(text))):  # تحقق: الملف يُقرأ كما كُتب
        raise AppError("فشل التحقق من الملف قبل الحفظ.", "Verification failed before saving.")
    return text


def load():
    if not os.path.exists(nss_path(NAME)):
        return {}
    with open(nss_path(NAME), encoding="utf-8-sig") as f:
        return parse(f.read())


# ---------- Shell ----------

def restart_explorer():
    exe = os.path.join(shell_dir(), "shell.exe")
    if os.path.exists(exe):
        subprocess.Popen([exe, "-restart", "-silent"], creationflags=0x08000000)
    else:
        subprocess.run(["taskkill", "/f", "/im", "explorer.exe"], creationflags=0x08000000)
        subprocess.Popen(["explorer.exe"])


def _taskbar_pid():
    user32 = ctypes.windll.user32
    user32.FindWindowW.restype = ctypes.c_void_p
    pid = ctypes.c_ulong()
    user32.GetWindowThreadProcessId(ctypes.c_void_p(user32.FindWindowW("Shell_TrayWnd", None)), ctypes.byref(pid))
    return pid.value


def apply(checked=False):
    """يعيد تشغيل Explorer. إن فُحصت الملفات مسبقًا يكفي أن يعود شريط المهام، وإلا ننتظر أخطاء السجل."""
    start = time.time()
    old = _taskbar_pid()
    restart_explorer()
    while time.time() - start < (15 if checked else 8):
        time.sleep(0.1)
        if checked and _taskbar_pid() not in (0, old):
            break
    return recent_errors(start)


def recent_errors(since, path=None):
    """أخطاء shell.log المسجلة بعد وقت معين (ثوانٍ منذ epoch)."""
    path = path or os.path.join(shell_dir(), "shell.log")
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except OSError:
        return []
    text = raw.decode("utf-16", errors="ignore") if raw[:2] in (b"\xff\xfe", b"\xfe\xff") or b"\x00" in raw[:200] \
        else raw.decode("utf-8", errors="ignore")
    errs = []
    for line in text.splitlines():
        m = re.match(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\s+\[(?:error|warning)\]\s*(.*)", line.strip())
        if m and time.mktime(time.strptime(m.group(1), "%Y-%m-%d %H:%M:%S")) >= since - 1:
            errs.append(m.group(2))
    return errs
