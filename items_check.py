"""فحص عناصر المستخدم: برنامج أو أيقونة أو سكربت لم يعد موجودًا، واقتراح مكانه الجديد.

القاعدة: لا تنبيه إلا على ما نستطيع الحكم عليه. تعابير Shell مثل @sys.bin، والروابط،
ومسارات الشبكة، والأقراص غير الموصولة، كلها تُترك بلا تنبيه.

© 2026 Ali Alhumedi - MIT License
"""

import ctypes
import glob
import os
import re
import uuid
import winreg

import items_file

EXE_EXTS = (".exe", ".com", ".bat", ".cmd", ".lnk")
# في الوسائط لا ننبّه إلا على ما يُشغَّل؛ ملف آخر غير موجود قد يكون ناتجًا سيُنشأ
SCRIPT = re.compile(r"\.(py|pyw|ps1|bat|cmd|vbs|js|mjs|jar|exe|msi|ahk|wsf|sh|rb|pl|lua)$", re.I)
ARG = re.compile(r'"([A-Za-z]:\\[^"]+)"|(?<!\S)([A-Za-z]:\\[^\s"]+)')
APP_PATHS = r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths"
HIVES = (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE)


def _exists(path):
    """True أو False، أو None إن لم نستطع الحكم. lstat لأن أسماء WindowsApps المستعارة لا تُتبع."""
    if ctypes.windll.kernel32.GetDriveTypeW(path[:3]) in (0, 1, 4):  # مجهول، غير موصول، شبكة
        return None
    try:
        os.lstat(path)
        return True
    except (FileNotFoundError, NotADirectoryError):
        return False
    except (OSError, ValueError):
        return None


def _reg(hive, key, name):
    try:
        with winreg.OpenKey(hive, key) as k:
            return os.path.expandvars(str(winreg.QueryValueEx(k, name)[0])).strip('"')
    except OSError:
        return ""


def _path_dirs():
    """PATH من الريجستري أيضًا: قد يكون تغيّر بعد تشغيل التطبيق."""
    text = ";".join((os.environ.get("PATH", ""), _reg(winreg.HKEY_CURRENT_USER, "Environment", "Path"),
                     _reg(winreg.HKEY_LOCAL_MACHINE,
                          r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment", "Path")))
    return dict.fromkeys(d.strip('" ') for d in text.split(";") if re.match(r"[A-Za-z]:\\", d.strip('" ')))


def _names(name):
    return [name] if name.lower().endswith(EXE_EXTS) else [name + e for e in EXE_EXTS]


def _find_program(name):
    """مثل ما يفعله Windows مع اسم بلا مسار: PATH ثم App Paths."""
    for n in _names(name):
        for d in _path_dirs():
            p = os.path.join(d, n)
            if _exists(p) and not _is_store_stub(p):
                yield p
        for hive in HIVES:
            p = _reg(hive, APP_PATHS + "\\" + n, "")
            if re.match(r"[A-Za-z]:\\", p) and _exists(p):
                yield p


def _is_store_stub(path):
    # python.exe داخل WindowsApps غالبًا رابط لصفحة المتجر لا برنامج، فلا نقترحه
    return "\\windowsapps\\python" in path.lower()


def _judge(field, value):
    """None: سليم أو لا نستطيع الحكم. وإلا المسار المفقود."""
    v = value.strip().strip('"')
    if not v or "@" in v or "%" in v:
        return None
    if field == "image":
        if items_file.RAW_IMAGE.match(v):
            return None
        v = re.sub(r",\s*-?\d+$", "", v)  # ‏app.dll,3
    if re.match(r"[A-Za-z]:\\", v):
        if _exists(v) is not False:
            return None
        if any(_exists(v + e) is not False for e in EXE_EXTS):
            return None
        head = re.match(r"(.+?\.(?:exe|bat|cmd|com))\s", v, re.I)  # وسائط داخل خانة البرنامج
        return None if head and _exists(head.group(1)) is not False else v
    if field == "cmd" and re.fullmatch(r"[^\\/:*?<>|]+", v):
        return None if next(_find_program(v), None) else v
    return None


def _versions(path):
    """المكان نفسه برقم إصدار آخر: C:\\Python315\\x تصبح C:\\Python314\\x. الأحدث أولًا."""
    parts = path.split("\\")
    found = set()
    for i, part in enumerate(parts[1:-1], 1):
        if re.search(r"\d", part):
            pattern = re.sub(r"\d[\d.]*", "[0-9]*", glob.escape(part))
            rest = [glob.escape(p) for p in parts[i + 1:]]
            found.update(glob.glob("\\".join(parts[:i] + [pattern] + rest)))
    return sorted(found, key=lambda p: [int(n) for n in re.findall(r"\d+", p)], reverse=True)


def _start_menu(name):
    """أهداف اختصارات قائمة ابدأ التي تحمل اسم البرنامج نفسه (واجهة IShellLinkW)."""
    ole = ctypes.windll.ole32
    ole.CoInitialize(None)
    guid = lambda s: (ctypes.c_byte * 16).from_buffer_copy(uuid.UUID(s).bytes_le)

    def call(obj, index, *args):
        table = ctypes.cast(obj, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
        types = [ctypes.c_void_p] + [type(a) if isinstance(a, ctypes._SimpleCData) else ctypes.c_void_p for a in args]
        return ctypes.WINFUNCTYPE(ctypes.c_long, *types)(table[index])(obj, *args)

    link, file = ctypes.c_void_p(), ctypes.c_void_p()
    if ole.CoCreateInstance(guid("00021401-0000-0000-C000-000000000046"), None, 1,
                            guid("000214F9-0000-0000-C000-000000000046"), ctypes.byref(link)):
        return []
    call(link, 0, ctypes.addressof(guid("0000010B-0000-0000-C000-000000000046")), ctypes.addressof(file))
    want = [n.lower() for n in _names(name)]
    out = []
    for base in (os.environ.get("APPDATA"), os.environ.get("ProgramData")):
        for lnk in glob.glob(os.path.join(base or "", r"Microsoft\Windows\Start Menu\**\*.lnk"), recursive=True):
            buf = ctypes.create_unicode_buffer(1024)
            if call(file, 5, ctypes.c_wchar_p(lnk), ctypes.c_ulong(0)) == 0:  # IPersistFile::Load
                call(link, 3, ctypes.addressof(buf), ctypes.c_int(1024), None, ctypes.c_ulong(0))  # GetPath
                if os.path.basename(buf.value).lower() in want and _exists(buf.value):
                    out.append(buf.value)
    call(file, 2)
    call(link, 2)
    return out


def _suggest(missing):
    name = os.path.basename(missing)
    if "\\" in missing:
        same = _versions(missing)
        if same:
            return same[0]
        if not name.lower().endswith(EXE_EXTS):
            return None
        found = next(_find_program(name), None)
        if found:
            return found
    return next(iter(_start_menu(name)), None)


def check(items):
    """[{index, field, missing, value}]. ‏index ترتيب العنصر في الشجرة، وvalue قيمة الخانة بعد الإصلاح أو None."""
    out, cache, index = [], {}, -1

    def suggest(path):
        if path not in cache:
            cache[path] = _suggest(path)
        return cache[path]

    def walk(nodes):
        nonlocal index
        for it in nodes:
            index += 1
            for field in ("cmd", "image"):
                value = str(it.get(field) or "")
                missing = _judge(field, value) if it.get("type") != "sep" else None
                if missing:
                    new = suggest(missing)
                    out.append({"index": index, "field": field, "missing": missing,
                                "value": value.replace(missing, new) if new else None})
            args = str(it.get("args") or "")
            lost = [p for p in (a or b for a, b in ARG.findall(args))
                    if SCRIPT.search(p) and "@" not in p and "%" not in p and _exists(p) is False]
            for p in dict.fromkeys(lost):
                new = suggest(p)
                out.append({"index": index, "field": "args", "missing": p,
                            "value": new and args.replace(p, new)})
            walk(it.get("children") or [])

    walk(items)
    return out
