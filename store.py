"""حفظ الأقسام الأربعة (الثيم والعناصر والقوائم والمخفيات) في عملية واحدة، والتراجع عنها.

الترتيب: نبني كل النصوص، ثم يفحصها Shell في نسخة معزولة، ثم نأخذ نسخة احتياطية
من الملفات كلها، ثم نكتب، ثم نطبّق مرة واحدة. أي فشل يعيد الملفات كلها كما كانت.

© 2026 Ali Alhumedi - MIT License
"""

import glob
import hashlib
import json
import os
import shutil
import threading
import time

import hide_file
import items_file
import menus_file
import settings_file
import shell_check
import theme_file
from theme_file import AppError

MODULES = {"theme": theme_file, "items": items_file, "menus": menus_file, "hide": hide_file}
LOCK = threading.Lock()


def _paths():
    """{الاسم داخل النسخة الاحتياطية: المسار الحقيقي}"""
    out = {m.NAME: theme_file.nss_path(m.NAME) for m in MODULES.values()}
    out["items.json"] = items_file.data_path()
    return out


def _rev(name):
    """بصمة ملفات القسم، نعرف بها أن نافذة أخرى حفظته بعد تحميله."""
    paths = _paths()
    names = [MODULES[name].NAME] + (["items.json"] if name == "items" else [])
    return hashlib.sha256(repr([_read(paths[n]) for n in names]).encode()).hexdigest()


def load():
    """كل الأقسام؛ فشل قسم لا يمنع عرض البقية، والواجهة تمنع حفظ القسم الفاشل."""
    out = {}
    for name, mod in MODULES.items():
        try:
            out[name] = {"ok": True, "data": mod.load(), "linked": mod.is_linked(), "rev": _rev(name)}
        except AppError as e:
            out[name] = {"ok": False, "error": [e.ar, e.en]}
        except Exception as e:
            out[name] = {"ok": False, "error": [str(e), str(e)]}
    return out


def _snapshots():
    return sorted(glob.glob(os.path.join(theme_file.BACKUP_DIR, "state-*")))


def can_undo():
    return bool(_snapshots())


def _snapshot():
    """نسخة من الملفات كلها. الرقم المتسلسل يمنع نسختين في الثانية نفسها من الكتابة فوق بعضهما."""
    root = theme_file.BACKUP_DIR
    tmp = os.path.join(root, "tmp-state")
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    for name, path in _paths().items():
        if os.path.exists(path):
            shutil.copyfile(path, os.path.join(tmp, name))
    old = _snapshots()
    seq = int(os.path.basename(old[-1]).split("-")[1]) + 1 if old else 1
    dest = os.path.join(root, f"state-{seq:06d}-{time.strftime('%Y%m%d-%H%M%S')}")
    os.rename(tmp, dest)
    return dest


def _read(path):
    try:
        with open(path, "rb") as f:
            return f.read()
    except FileNotFoundError:
        return None


def _write(path, data):
    if os.path.dirname(path) == theme_file.DATA_DIR:
        if data is None:
            if os.path.exists(path):
                os.remove(path)
            return
        # هنا نملك المجلد، فالكتابة ذرية: انقطاعها لا يتلف الملف القديم
        with open(path + ".tmp", "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(path + ".tmp", path)
        return
    if data is None:
        return  # لا صلاحية لنا على حذف ملفات imports
    try:
        # الكتابة في نفس الملف: الصلاحية على الملف وحده لا تسمح بإنشاء ملف مؤقت بجانبه
        with open(path, "r+b") as f:
            f.write(data)
            f.truncate()
    except (PermissionError, FileNotFoundError):
        raise AppError("لا توجد صلاحية كتابة على الملف. شغّل الإعداد أولًا: " + path,
                       "No write permission on this file. Run the setup first: " + path)


def _replace(files):
    """يكتب {المسار: المحتوى} كلها، أو يعيدها كلها كما كانت."""
    old = {p: _read(p) for p in files}
    done = []
    try:
        for p, data in files.items():
            done.append(p)
            _write(p, data)
    except Exception:
        for p in reversed(done):
            try:
                _write(p, old[p])
            except Exception:
                pass  # نكمل إرجاع البقية، والخطأ الأول هو الذي يُعرض
        raise


def _files_of(snapshot):
    return {path: _read(os.path.join(snapshot, name)) for name, path in _paths().items()}


def _ours(errors):
    """أخطاء ملفات الواجهة وحدها. أخطاء الاستيراد تذكر اسم القائمة لا ui-menus."""
    names = [m.NAME for m in MODULES.values()] + [k + ".nss" for k in menus_file.MENUS]
    return [e for e in errors if any(n in e for n in names)]


def _apply(checked):
    """يرجع (الطريقة، الأخطاء). دون فحص مسبق لا بد من إعادة التشغيل لأنها وحدها تكشف الخطأ."""
    if checked and settings_file.load()["apply"] == "manual":
        return "manual", []
    return "restart", theme_file.apply(checked)


def reapply():
    """إعادة تشغيل Explorer بالملفات الحالية."""
    with LOCK:
        errors = shell_check.check({})
        after = theme_file.apply(errors is not None)
        return after if errors is None else errors


def save(changes, revs=None):
    """revs: بصمات الأقسام وقت تحميلها. غيابها يعني أن المستخدم وافق على الكتابة فوق ما حفظه غيره."""
    if not isinstance(changes, dict) or not changes or set(changes) - set(MODULES):
        raise AppError("لا يوجد ما يُحفظ.", "Nothing to save.")
    with LOCK:
        if revs is not None and any(revs.get(n) != _rev(n) for n in changes):
            return {"conflict": True}
        texts = {MODULES[n].NAME: MODULES[n].build(d).replace("\n", "\r\n").encode("utf-8-sig")
                 for n, d in changes.items()}
        files = {theme_file.nss_path(n): t for n, t in texts.items()}
        if "items" in changes:
            items_file.load()  # ملف تالف؟ نتوقف هنا ولا نكتب فوقه
            files[items_file.data_path()] = json.dumps(changes["items"], ensure_ascii=False, indent=1).encode("utf-8")
        errors = shell_check.check(texts)
        checked = errors is not None
        if checked and _ours(errors):
            return {"rejected": True, "errors": _ours(errors)}
        os.makedirs(theme_file.BACKUP_DIR, exist_ok=True)
        snap = _snapshot()
        try:
            _replace(files)
        except Exception:
            shutil.rmtree(snap, ignore_errors=True)
            raise
        applied, after = _apply(checked)
        if not checked and _ours(after):
            _replace(_files_of(snap))
            shutil.rmtree(snap, ignore_errors=True)
            theme_file.apply(False)
            return {"rejected": True, "errors": _ours(after)}
        for p in _snapshots()[:-theme_file.KEEP_BACKUPS]:
            shutil.rmtree(p, ignore_errors=True)
        return {"rejected": False, "errors": errors if checked else after, "applied": applied,
                "sections": load(), "canUndo": True}


def undo():
    """يرجع الأقسام كلها إلى ما قبل آخر حفظ."""
    with LOCK:
        old = _snapshots()
        if not old:
            raise AppError("لا توجد نسخة سابقة.", "No previous version.")
        _replace(_files_of(old[-1]))
        shutil.rmtree(old[-1], ignore_errors=True)
        applied, errors = _apply(True)  # هذه الملفات قبلها Shell من قبل
        return {"errors": errors, "applied": applied, "sections": load(), "canUndo": can_undo()}
