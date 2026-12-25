"""فحص الملفات بمحلّل Shell نفسه قبل أن تصل إلى القائمة الحقيقية.

shell.dll يقرأ shell.nss من المجلد الذي هو فيه، في أي عملية تحمّله، ويكتب أخطاءه في
shell.log بجانبه. ننسخه مع الإعدادات إلى مجلد مؤقت ونحمّله في عملية منفصلة قصيرة،
فلا يتأثر Explorer ولا ملفات المستخدم.

© 2026 Ali Alhumedi - MIT License
"""

import ctypes
import os
import shutil
import subprocess
import sys
import tempfile
import uuid

import theme_file

FLAG = "--check-shell"
CONTEXT_MENU = "BAE3934B-8A6A-4BFB-81BD-3FC599A1BAF1"


def worker(stage):
    """يعمل في العملية المنفصلة: يحمّل النسخة ويطلب صنف القائمة، فيقرأ Shell الإعدادات."""
    ctypes.windll.ole32.CoInitialize(None)
    dll = ctypes.WinDLL(os.path.join(stage, "shell.dll"))
    guid = lambda s: (ctypes.c_byte * 16).from_buffer_copy(uuid.UUID(s).bytes_le)
    out = ctypes.c_void_p()
    dll.DllGetClassObject(guid(CONTEXT_MENU), guid("00000001-0000-0000-C000-000000000046"), ctypes.byref(out))
    os._exit(0)


def _run(stage):
    log = os.path.join(stage, "shell.log")
    if os.path.exists(log):
        os.remove(log)
    me = [sys.executable] if getattr(sys, "frozen", False) else \
        [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "app.pyw")]
    r = subprocess.run(me + [FLAG, stage], timeout=15, creationflags=0x08000000,
                       stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return theme_file.recent_errors(0, log) if r.returncode == 0 else None


def check(files):
    """files: {اسم الملف في imports: محتواه}. يرجع قائمة الأخطاء، أو None إن تعذّر الفحص."""
    src = theme_file.shell_dir()
    stage = tempfile.mkdtemp(prefix="NilesoftShellUI-check-")
    try:
        for name in ("shell.dll", "shell.nss"):
            shutil.copyfile(os.path.join(src, name), os.path.join(stage, name))
        shutil.copytree(os.path.join(src, "imports"), os.path.join(stage, "imports"))
        for name, data in files.items():
            with open(os.path.join(stage, "imports", name), "wb") as f:
                f.write(data)
        errors = _run(stage)
        if errors != []:
            return errors and [e.replace(stage, src) for e in errors]
        # الصمت لا يكفي: خطأ مقصود يثبت أن Shell قرأ الملفات فعلًا ولم يتجاهلها
        with open(os.path.join(stage, "shell.nss"), "ab") as f:
            f.write(b"\r\nitem(((\r\n")
        return [] if _run(stage) else None
    except (OSError, subprocess.SubprocessError):
        return None
    finally:
        shutil.rmtree(stage, ignore_errors=True)
