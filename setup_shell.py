"""إعداد أول مرة: يربط ملفات الواجهة بـ shell.nss ويعطي المستخدم صلاحية الكتابة عليها.

مجلد Shell في Program Files لا يُكتب إلا بصلاحية المسؤول، لذلك نجهّز الملفات
في مجلد مؤقت ثم نشغّل سكربت PowerShell واحدًا بصلاحية المسؤول (نافذة UAC).
أي برنامج عادي يستطيع تعديل المجلد المؤقت أثناء انتظار UAC، لذلك يُمرَّر السكربت نفسه
في سطر الأمر لا في ملف، ومعه بصمة كل ملف: يقرأ الملف مرة، ويقارن بصمته، ويكتب ما قرأه.
ينسخ shell.nss إلى shell.nss.bak مرة واحدة، وينشئ ملفات ui-*.nss الناقصة،
ويمنح المستخدم الحالي صلاحية التعديل عليها وحدها، ثم يضع shell.nss الجديد.

© 2026 Ali Alhumedi - MIT License
"""

import base64
import ctypes
import hashlib
import os
import re
import shutil
import subprocess
import tempfile

import hide_file
import items_file
import menus_file
import theme_file
from theme_file import AppError

MODULES = (theme_file, hide_file, menus_file, items_file)
FILES = [m.NAME for m in MODULES]

# أسطر shell.nss الأصلية التي تحل محلها ملفات الواجهة
THEME_RE = re.compile(r"^[ \t]*import 'imports/theme\.nss'[ \t]*$", re.M)
MODIFY_RE = re.compile(r"^[ \t]*import 'imports/modify\.nss'[ \t]*$", re.M)
BLOCKS = {
    "pin": re.compile(r'^[ \t]*menu\(mode="multiple" title="Pin/Unpin" image=icon\.pin\)\s*\{\s*\}[ \t]*$', re.M),
    "more": re.compile(r"^[ \t]*menu\(mode=\"multiple\" title=title\.more_options image=icon\.more_options\)\s*\{\s*\}[ \t]*$", re.M),
}
for _k in ("terminal", "file-manage", "develop", "goto", "taskbar"):
    BLOCKS[_k] = re.compile(r"^[ \t]*import 'imports/%s\.nss'[ \t]*$" % _k, re.M)


def _writable(path):
    try:
        with open(path, "r+b"):
            return True
    except OSError:
        return False


def needed():
    """هل ينقص شيء: ملف غير مربوط أو غير قابل للكتابة؟"""
    if not os.path.exists(os.path.join(theme_file.shell_dir(), "shell.nss")):
        return True
    return not all(m.is_linked() for m in MODULES) or not all(
        _writable(theme_file.nss_path(f)) for f in FILES)


def link(text):
    """يرجع (نص shell.nss بعد الربط، حالة قوائم Shell). لا يغيّر ما هو مربوط أصلًا."""
    menus = None
    if menus_file.IMPORT_LINE not in text:
        menus, first = {}, None
        for k, rx in BLOCKS.items():
            m = rx.search(text)
            menus[k] = bool(m)
            if m:
                first = m.start() if first is None else min(first, m.start())
        marker = "\0MENUS\0"
        if first is None:
            text = text.rstrip("\n") + "\n\n" + marker + "\n"
        else:
            text = text[:first] + marker + "\n" + text[first:]
            for rx in BLOCKS.values():
                text = rx.sub("", text, count=1)
        text = text.replace(marker, menus_file.IMPORT_LINE)
    if items_file.IMPORT_LINE not in text:
        text = text.replace(menus_file.IMPORT_LINE, menus_file.IMPORT_LINE + "\n" + items_file.IMPORT_LINE, 1)
    if theme_file.IMPORT_LINE not in text:
        if THEME_RE.search(text):
            text = THEME_RE.sub(theme_file.IMPORT_LINE, text, count=1)
        else:
            i = text.find("import ")
            text = text[:i] + theme_file.IMPORT_LINE + "\n" + text[i:] if i >= 0 else text + theme_file.IMPORT_LINE + "\n"
    if hide_file.IMPORT_LINE not in text:
        m = MODIFY_RE.search(text)
        at = m.end() if m else text.find(theme_file.IMPORT_LINE) + len(theme_file.IMPORT_LINE)
        text = text[:at] + "\n" + hide_file.IMPORT_LINE + text[at:]
    text = re.sub(r"\n{3,}", "\n\n", text).rstrip("\n") + "\n"
    return text, menus


def _first_theme(shell):
    """ملف الثيم الأول: نسخة من theme.nss إن فهمناه، حتى لا يتغير شكل القائمة."""
    try:
        with open(os.path.join(shell, "imports", "theme.nss"), encoding="utf-8-sig") as f:
            return theme_file.build(theme_file.parse(f.read()))
    except (OSError, AppError):
        return "theme\n{\n}\n"


def _sid():
    exe = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "whoami.exe")
    out = subprocess.run([exe, "/user", "/fo", "csv", "/nh"], capture_output=True, text=True,
                         creationflags=0x08000000).stdout
    sid = out.strip().split(",")[-1].strip('"')
    if not re.fullmatch(r"S-1-[0-9-]+", sid):
        raise AppError("تعذّر معرفة حساب المستخدم.", "Could not identify the user account.")
    return sid


def _ps(s):
    return "'" + s.replace("'", "''") + "'"


def script(shell, tmp, files, sid):
    """سكربت المسؤول. أوامر .NET وحدها ومسارات كاملة: لا وحدات PowerShell ولا PATH يمكن للمستخدم تبديلها."""
    hashes = "; ".join(f"{_ps(n)} = '{hashlib.sha256(b).hexdigest()}'" for n, b in files.items())
    return f"""$ErrorActionPreference = 'Stop'
$s = {_ps(shell)}; $t = {_ps(tmp)}; $h = @{{ {hashes} }}
function Read-Checked($n) {{
  $b = [IO.File]::ReadAllBytes("$t\\$n")
  $x = [BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash($b)).Replace('-', '')
  if ($x -ne $h[$n]) {{ [Environment]::Exit(3) }}
  return ,$b
}}
$new = Read-Checked 'shell.nss'
$ui = @{{}}; foreach ($n in {", ".join(_ps(f) for f in FILES)}) {{ $ui[$n] = Read-Checked $n }}
if (-not [IO.File]::Exists("$s\\shell.nss.bak")) {{ [IO.File]::Copy("$s\\shell.nss", "$s\\shell.nss.bak") }}
foreach ($n in $ui.Keys) {{
  $f = "$s\\imports\\$n"
  if (-not [IO.File]::Exists($f)) {{ [IO.File]::WriteAllBytes($f, $ui[$n]) }}
  & ([Environment]::SystemDirectory + '\\icacls.exe') $f /grant '*{sid}:(M)' > $null
  if ($LASTEXITCODE) {{ [Environment]::Exit(2) }}
}}
[IO.File]::WriteAllBytes("$s\\shell.nss", $new)
"""


def _powershell():
    buf = ctypes.create_unicode_buffer(260)
    ctypes.windll.kernel32.GetSystemDirectoryW(buf, 260)
    return os.path.join(buf.value, "WindowsPowerShell", "v1.0", "powershell.exe")


def _encoded(text):
    return base64.b64encode(text.encode("utf-16-le")).decode()


def run():
    shell = theme_file.shell_dir()
    shell_nss = os.path.join(shell, "shell.nss")
    if not os.path.exists(shell_nss):
        raise AppError("لم أجد Nilesoft Shell. ثبّته أولًا من nilesoft.org ثم أعد المحاولة.",
                       "Nilesoft Shell was not found. Install it from nilesoft.org, then try again.")
    with open(shell_nss, encoding="utf-8-sig") as f:
        text, menus = link(f.read().replace("\r\n", "\n"))

    bodies = {"shell.nss": text, theme_file.NAME: _first_theme(shell), hide_file.NAME: hide_file.build([]),
              menus_file.NAME: menus_file.build(menus or menus_file.load()),
              items_file.NAME: items_file.build(items_file.load())}
    files = {n: b.replace("\n", "\r\n").encode("utf-8-sig") for n, b in bodies.items()}
    tmp = tempfile.mkdtemp(prefix="NilesoftShellUI-")
    try:
        for name, data in files.items():
            with open(os.path.join(tmp, name), "wb") as f:
                f.write(data)
        # نافذة UAC: إن رفضها المستخدم يفشل Start-Process ويرجع رمزًا غير صفري
        ps = _powershell()
        cmd = (f"$p = Start-Process {_ps(ps)} -Verb RunAs -Wait -PassThru -WindowStyle Hidden "
               f"-ArgumentList '-NoProfile -EncodedCommand {_encoded(script(shell, tmp, files, _sid()))}'; exit $p.ExitCode")
        r = subprocess.run([ps, "-NoProfile", "-Command", cmd], capture_output=True, creationflags=0x08000000)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if r.returncode != 0 or needed():
        raise AppError("لم يكتمل الإعداد. وافق على نافذة صلاحية المسؤول ثم أعد المحاولة.",
                       "Setup did not finish. Accept the administrator prompt, then try again.")


if __name__ == "__main__":  # فحص ذاتي على shell.nss الافتراضي من Nilesoft
    DEFAULT = """settings
{
\tpriority=1
}

import 'imports/theme.nss'
import 'imports/images.nss'

import 'imports/modify.nss'

menu(mode="multiple" title="Pin/Unpin" image=icon.pin)
{
}

menu(mode="multiple" title=title.more_options image=icon.more_options)
{
}

import 'imports/terminal.nss'
import 'imports/file-manage.nss'
import 'imports/develop.nss'
import 'imports/goto.nss'
import 'imports/taskbar.nss'
"""
    out, menus = link(DEFAULT)
    print(out)
    assert all(m.IMPORT_LINE in out for m in MODULES)
    assert "imports/theme.nss" not in out and "terminal.nss" not in out and "Pin/Unpin" not in out
    assert out.index("ui-hide") > out.index("modify.nss") and out.index("ui-items") > out.index("ui-menus")
    assert menus == {k: True for k in BLOCKS}, menus
    assert link(out) == (out, None)  # مرة ثانية لا تغيّر شيئًا
    out2, menus2 = link(DEFAULT.replace("import 'imports/develop.nss'\n", ""))
    assert menus2["develop"] is False and menus2["goto"] is True
    print("ok")
