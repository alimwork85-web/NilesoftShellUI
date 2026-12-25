"""إعدادات التطبيق نفسه: اللغة وطريقة التطبيق، في settings.json داخل AppData.

localStorage لا يصلح لها: المتصفح يربطه بالمنفذ، والمنفذ يتغير في كل تشغيل.

© 2026 Ali Alhumedi - MIT License
"""

import ctypes
import json
import os

import theme_file

CHOICES = {"lang": ("ar", "en"), "apply": ("restart", "manual")}


def _windows_lang():
    return "ar" if ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF == 0x01 else "en"


def load():
    out = {"lang": _windows_lang(), "apply": "restart"}
    try:
        with open(os.path.join(theme_file.DATA_DIR, "settings.json"), encoding="utf-8") as f:
            saved = json.load(f)
        out.update({k: saved[k] for k, ok in CHOICES.items() if saved.get(k) in ok})
    except (OSError, ValueError, AttributeError):
        pass  # ملف ناقص أو تالف: الإعدادات الافتراضية تكفي
    return out


def save(patch):
    out = load()
    out.update({k: patch[k] for k, ok in CHOICES.items() if patch.get(k) in ok})
    path = os.path.join(theme_file.DATA_DIR, "settings.json")
    os.makedirs(theme_file.DATA_DIR, exist_ok=True)
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(out, f)
    os.replace(path + ".tmp", path)
    return out
