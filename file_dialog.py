"""نافذة Windows لاختيار ملف: المتصفح لا يعطي الصفحة المسار الكامل.

© 2026 Ali Alhumedi - MIT License
"""

import ctypes
from ctypes import wintypes


class _OpenFileName(ctypes.Structure):
    _fields_ = [("lStructSize", wintypes.DWORD), ("hwndOwner", wintypes.HWND), ("hInstance", wintypes.HINSTANCE),
                ("lpstrFilter", wintypes.LPCWSTR), ("lpstrCustomFilter", wintypes.LPWSTR),
                ("nMaxCustFilter", wintypes.DWORD), ("nFilterIndex", wintypes.DWORD), ("lpstrFile", wintypes.LPWSTR),
                ("nMaxFile", wintypes.DWORD), ("lpstrFileTitle", wintypes.LPWSTR), ("nMaxFileTitle", wintypes.DWORD),
                ("lpstrInitialDir", wintypes.LPCWSTR), ("lpstrTitle", wintypes.LPCWSTR), ("Flags", wintypes.DWORD),
                ("nFileOffset", wintypes.WORD), ("nFileExtension", wintypes.WORD), ("lpstrDefExt", wintypes.LPCWSTR),
                ("lCustData", wintypes.LPARAM), ("lpfnHook", ctypes.c_void_p), ("lpTemplateName", wintypes.LPCWSTR),
                ("pvReserved", ctypes.c_void_p), ("dwReserved", wintypes.DWORD), ("FlagsEx", wintypes.DWORD)]


FILTERS = {"cmd": "*.exe;*.com;*.bat;*.cmd", "image": "*.ico;*.exe;*.dll;*.png;*.svg;*.bmp"}


def pick(kind, owner, lang):
    """يرجع المسار الكامل، أو "" إن أُلغي الاختيار."""
    ctypes.windll.ole32.CoInitialize(None)
    en = lang == "en"
    name = {"cmd": ("البرامج", "Programs"), "image": ("الأيقونات والصور", "Icons and images")}[kind][en]
    buf = ctypes.create_unicode_buffer(2048)
    # الملفات القابلة للاختيار فقط، ودون تغيير المجلد الحالي، ونتبع الاختصارات إلى أهدافها
    ofn = _OpenFileName(lStructSize=ctypes.sizeof(_OpenFileName), hwndOwner=owner,
                        lpstrFilter=f"{name}\0{FILTERS[kind]}\0{'All files' if en else 'كل الملفات'}\0*.*\0",
                        lpstrFile=ctypes.cast(buf, wintypes.LPWSTR), nMaxFile=2048, Flags=0x1000 | 0x800 | 0x8 | 0x80000)
    return buf.value if ctypes.windll.comdlg32.GetOpenFileNameW(ctypes.byref(ofn)) else ""
