"""فحص ملف الإعدادات المستورد قبل عرضه.

الملف قد يأتي من أي أحد. كل قيمة تُفحص بنوعها، والحقول المجهولة تُسقط. وأخطر ما فيه
تعابير Shell بعد @: ينفذها Shell عند فتح القائمة لا عند الضغط، فلا نقبل منها إلا
قراءة المسارات المعروفة.

© 2026 Ali Alhumedi - MIT License
"""

import re

import hide_file
import items_file
import menus_file
import theme_file
from theme_file import AppError

FORMAT, VERSION = "NilesoftShellUI", 1
MAX_ITEMS, MAX_DEPTH, MAX_TEXT = 1000, 8, 2000
ITEM_FIELDS = {"title": str, "cmd": str, "args": str, "image": str, "exts": str, "where": str, "mode": str,
               "passPath": bool, "shift": bool, "top": bool, "admin": bool, "hidden": bool}
SAFE_AT = re.compile(r"@(sel\.(path|dir|directory|parent|name|title|file|file\.name|file\.title|file\.ext)"
                     r"|sys\.(bin|bin32|bin64|dir|path|root|prog|prog32|temp|users|appdata)"
                     r"|user\.(home|desktop|documents|downloads|appdata|localappdata|temp))(?![A-Za-z0-9_.(\[])")
THEME_WORD = re.compile(r"#[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?|(color|view)\.[a-z_]+|[a-z]+|-?\d+(\.\d+)?")


# مسار شبكة: أيقونته تُقرأ عند فتح القائمة، فيتصل الجهاز بخادم غريب قبل أي ضغطة
NETWORK = re.compile(r'\s*"?[\\/]{2}')


def _bad(ar, en):
    raise AppError(ar, en)


def _text(value, where):
    if len(value) > MAX_TEXT or re.search(r"[\x00-\x1f\x7f\u202a-\u202e\u2066-\u2069]", value):
        _bad(f"نص غير صالح في «{where}».", f"invalid text in “{where}”.")
    return value


def _item(raw, depth, count, skipped):
    kind = raw.get("type") if isinstance(raw, dict) else None
    if kind not in ("item", "menu", "sep"):
        _bad("عنصر غير صالح.", "an item is not valid.")
    it = {"type": kind}
    title = str(raw.get("title", ""))[:60]
    for key, typ in ITEM_FIELDS.items():
        if kind != "sep" and key in raw and raw[key] is not None:
            if type(raw[key]) is not typ:
                _bad(f"قيمة {key} غير صالحة في «{title}».", f"invalid {key} in “{title}”.")
            it[key] = _text(raw[key], title) if typ is str else raw[key]
    if any("@" in SAFE_AT.sub("", it.get(k, "")) for k in ("title", "cmd", "args", "image")):
        _bad(f"في «{title}» أمر Shell قد يعمل بمجرد فتح القائمة.",
             f"“{title}” holds Shell code that could run as soon as the menu opens.")
    if any(NETWORK.match(it.get(k, "")) for k in ("cmd", "image")):
        _bad(f"في «{title}» مسار على الشبكة، وقد يتصل به جهازك بمجرد فتح القائمة.",
             f"“{title}” uses a network path, which your PC could contact as soon as the menu opens.")
    # يفحص المكان والامتدادات والعلامات. العنصر المخفي قد يُحفظ ناقصًا، فنقبله ناقصًا
    draft = {k: it.get(k) or "x" for k in ("title", "cmd")} if it.get("hidden") else {}
    items_file.build([{**it, **draft, "hidden": False, "children": []}])
    if kind == "menu":
        it["children"] = _items(raw.get("children", []), depth + 1, count, skipped)
    return it


def _items(nodes, depth, count, skipped):
    """العنصر المرفوض يُترك وحده ويُذكر سببه في skipped، فلا يضيع بقية الملف."""
    if not isinstance(nodes, list) or depth > MAX_DEPTH:
        _bad("قائمة العناصر غير صالحة.", "the items list is not valid.")
    out = []
    for raw in nodes:
        count[0] += 1
        try:
            if count[0] > MAX_ITEMS:
                _bad("عناصره كثيرة جدًا.", "it holds too many items.")
            out.append(_item(raw, depth, count, skipped))
        except AppError as e:
            if count[0] > MAX_ITEMS:
                raise
            skipped.append([e.ar, e.en])
    return out


def _theme(value, key, depth=0):
    if isinstance(value, dict) and depth <= MAX_DEPTH:
        return {str(k): _theme(v, str(k), depth + 1) for k, v in value.items()}
    if isinstance(value, list) and len(value) <= 20 and depth <= MAX_DEPTH:
        return [_theme(v, key, depth + 1) for v in value]
    if isinstance(value, bool) or (type(value) is int and abs(value) <= 10000):
        return value
    if isinstance(value, str):
        ok = re.fullmatch(r'[^"\\@\x00-\x1f]{0,100}', value) if key == "name" else THEME_WORD.fullmatch(value)
        if ok:
            return value
    _bad(f"قيمة ثيم غير صالحة: {key}", f"invalid theme value: {key}")


def clean(doc):
    """يرجع (الأقسام السليمة، أسباب العناصر المتروكة)."""
    skipped = []
    try:
        return _clean(doc, skipped), skipped
    except AppError as e:
        raise AppError("لم أستورد الملف: " + e.ar, "The file was not imported: " + e.en)


def _clean(doc, skipped):
    if not isinstance(doc, dict) or doc.get("format") != FORMAT:
        _bad("ليس ملف إعدادات لهذا التطبيق.", "it is not a settings file for this app.")
    if type(doc.get("version")) is not int or doc["version"] != VERSION:
        _bad("رقم صيغته غير مدعوم. حدّث التطبيق ثم أعد المحاولة.",
             "its format version is not supported. Update the app, then try again.")
    out = {}
    if "theme" in doc:
        if not isinstance(doc["theme"], dict):
            _bad("الثيم غير صالح.", "the theme is not valid.")
        out["theme"] = _theme(doc["theme"], "theme")
        theme_file.build(out["theme"])
    if "items" in doc:
        out["items"] = _items(doc["items"], 1, [0], skipped)
    if "menus" in doc:
        menus = doc["menus"]
        if not isinstance(menus, dict) or any(type(v) is not bool for v in menus.values()):
            _bad("قوائم Shell غير صالحة.", "the Shell menus are not valid.")
        menus_file.build(menus)
        out["menus"] = menus
    if "hide" in doc:
        rows = doc["hide"]
        if not isinstance(rows, list) or len(rows) > MAX_ITEMS:
            _bad("قائمة المخفيات غير صالحة.", "the hidden list is not valid.")
        out["hide"] = []
        for r in rows:
            key = "id" if isinstance(r, dict) and r.get("id") else "find"
            if not isinstance(r, dict) or type(r.get(key)) is not str or type(r.get("hidden", True)) is not bool:
                _bad("عنصر مخفي غير صالح.", "a hidden entry is not valid.")
            out["hide"].append({key: _text(r[key], r[key][:60]), "hidden": r.get("hidden", True)})
        hide_file.build(out["hide"])
    if not out:
        _bad("لا يحوي أي قسم.", "it holds no sections.")
    return out
