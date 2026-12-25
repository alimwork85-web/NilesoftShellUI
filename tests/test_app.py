"""اختبارات البيانات والمنطق. كلها على مجلد Shell مؤقت، ولا تعيد تشغيل Explorer.

التشغيل: python -m unittest discover tests
"""

import ctypes
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import items_check  # noqa: E402
import items_file  # noqa: E402
import menus_file  # noqa: E402
import settings_file  # noqa: E402
import setup_shell  # noqa: E402
import share_file  # noqa: E402
import shell_check  # noqa: E402
import store  # noqa: E402
import theme_file  # noqa: E402

REAL_SHELL = theme_file.shell_dir()
HAS_SHELL = os.path.exists(os.path.join(REAL_SHELL, "shell.dll"))


def item(**kw):
    return {"type": "item", "title": "x", "cmd": "notepad.exe", **kw}


def theme(color):
    return {"background": {"color": color}}


class Sandbox(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, True)
        self.shell = os.path.join(self.root, "shell")
        self.data = os.path.join(self.root, "data")
        os.makedirs(os.path.join(self.shell, "imports"))
        os.makedirs(self.data)
        self.restarts = []
        self.log = []  # ما سيظهر في السجل بعد كل إعادة تشغيل
        for target, name, value in (
                (theme_file, "shell_dir", lambda: self.shell),
                (theme_file, "DATA_DIR", self.data),
                (theme_file, "BACKUP_DIR", os.path.join(self.data, "backups")),
                (theme_file, "apply", self.apply),
                (shell_check, "check", lambda files: [])):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)
        for mod in store.MODULES.values():
            with open(theme_file.nss_path(mod.NAME), "w", encoding="utf-8-sig") as f:
                f.write(mod.build({} if mod in (theme_file, menus_file) else []))

    def apply(self, checked=False):
        self.restarts.append(checked)
        return self.log.pop(0) if self.log else []

    def files(self):
        return {p: store._read(p) for p in store._paths().values()}


class Save(Sandbox):
    def test_all_sections_one_apply_one_undo(self):
        before = self.files()
        r = store.save({"theme": theme("#111111"), "items": [item()], "menus": {"goto": False},
                        "hide": [{"find": "*A*", "hidden": True}]})
        self.assertFalse(r["rejected"])
        self.assertEqual(len(self.restarts), 1)
        self.assertEqual(r["sections"]["theme"]["data"], theme("#111111"))
        self.assertEqual(r["sections"]["items"]["data"], [item()])
        self.assertFalse(r["sections"]["menus"]["data"]["goto"])
        store.undo()
        self.assertEqual(self.files(), before)

    def test_fast_saves_keep_every_backup(self):
        for c in ("#AAAAAA", "#BBBBBB", "#CCCCCC"):
            store.save({"theme": theme(c)})
        self.assertEqual(store.undo()["sections"]["theme"]["data"], theme("#BBBBBB"))
        self.assertEqual(store.undo()["sections"]["theme"]["data"], theme("#AAAAAA"))

    def test_backups_are_trimmed(self):
        with mock.patch.object(theme_file, "KEEP_BACKUPS", 3):
            for n in range(6):
                store.save({"items": [item(title=str(n))]})
        self.assertEqual(len(store._snapshots()), 3)

    def test_rejected_before_writing(self):
        before = self.files()
        for bad in ('line[1] "ui-hide.nss"', "x 'goto.nss'"):
            with mock.patch.object(shell_check, "check", lambda f: [bad]):
                r = store.save({"hide": [{"find": "*A*", "hidden": True}], "items": [item()]})
            self.assertTrue(r["rejected"])
        self.assertEqual(self.files(), before)
        self.assertEqual((self.restarts, store.can_undo()), ([], False))

    def test_rejected_after_restart_restores_everything(self):
        before = self.files()
        for name in ("ui-hide.nss", "ui-theme.nss", "ui-items.nss", "ui-menus.nss"):
            self.log = [[f'line[1] "{name}"']]
            with mock.patch.object(shell_check, "check", lambda f: None):
                r = store.save({"hide": [{"find": "*A*", "hidden": True}], "items": [item()], "theme": theme("#111111")})
            self.assertTrue(r["rejected"], name)
            self.assertEqual(self.files(), before)
            self.assertFalse(store.can_undo())

    def test_error_in_another_file_does_not_block(self):
        with mock.patch.object(shell_check, "check", lambda f: ['line[1] "images.nss"']):
            r = store.save({"items": [item()]})
        self.assertFalse(r["rejected"])
        self.assertEqual(r["errors"], ['line[1] "images.nss"'])

    def test_write_failure_restores_everything(self):
        store.save({"items": [item(title="old")], "theme": theme("#111111")})
        before, count, real = self.files(), len(store._snapshots()), store._write
        for fail_at in (1, 2, 3):
            calls = []

            def flaky(path, data):
                calls.append(path)
                if len(calls) == fail_at:
                    raise OSError("disk full")
                real(path, data)
            with mock.patch.object(store, "_write", flaky), self.assertRaises(OSError):
                store.save({"items": [item(title="new")], "theme": theme("#222222")})
            self.assertEqual(self.files(), before)
            self.assertEqual(len(store._snapshots()), count)

    def test_items_json_survives_interrupted_write(self):
        store.save({"items": [item(title="keep")]})
        with mock.patch.object(os, "fsync", side_effect=OSError("power cut")), self.assertRaises(OSError):
            store.save({"items": [item(title="new")]})
        self.assertEqual(items_file.load()[0]["title"], "keep")

    def test_corrupt_items_are_not_overwritten(self):
        with open(items_file.data_path(), "w") as f:
            f.write("[{")
        self.assertFalse(store.load()["items"]["ok"])
        with self.assertRaises(ValueError):
            store.save({"items": []})
        self.assertEqual(store._read(items_file.data_path()), b"[{")
        self.assertFalse(store.save({"theme": theme("#111111")})["rejected"])  # بقية الأقسام تُحفظ

    def test_manual_apply(self):
        settings_file.save({"apply": "manual"})
        self.assertEqual(store.save({"items": [item()]})["applied"], "manual")
        self.assertEqual(self.restarts, [])
        with mock.patch.object(shell_check, "check", lambda f: None):  # لا فحص مسبق: لا بد من إعادة التشغيل
            self.assertEqual(store.save({"items": []})["applied"], "restart")

    def test_nothing_or_unknown(self):
        for bad in ({}, None, {"other": 1}):
            with self.assertRaises(theme_file.AppError):
                store.save(bad)


class Conflict(Sandbox):
    def test_stale_window_does_not_overwrite(self):
        """نافذتان حمّلتا الحالة نفسها: الثانية تُسأل قبل أن تمحو ما حفظته الأولى."""
        rev = {k: s["rev"] for k, s in store.load().items()}
        store.save({"items": [item(title="A")]}, rev)
        self.assertEqual(store.save({"items": [item(title="B")]}, rev), {"conflict": True})
        self.assertEqual(items_file.load()[0]["title"], "A")
        store.save({"hide": [{"find": "*z*", "hidden": True}]}, rev)  # قسم آخر لم يتغير: لا تعارض
        store.save({"items": [item(title="B")]})  # بعد موافقة المستخدم
        self.assertEqual(items_file.load()[0]["title"], "B")


class QuoteMessage(unittest.TestCase):
    def test_shows_only_what_the_user_typed(self):
        with self.assertRaises(theme_file.AppError) as e:
            items_file.build([item(args="it's", passPath=True)])
        self.assertTrue(e.exception.en.endswith(": it's"), e.exception.en)


class Settings(Sandbox):
    def test_saved_and_first_run(self):
        for code, lang in ((0x0401, "ar"), (0x0409, "en"), (0x0C01, "ar")):
            with mock.patch.object(settings_file.ctypes, "windll") as w:
                w.kernel32.GetUserDefaultUILanguage.return_value = code
                self.assertEqual(settings_file.load()["lang"], lang)
        settings_file.save({"lang": "en"})
        settings_file.save({"apply": "manual", "lang": "<script>", "x": 1})
        self.assertEqual(settings_file.load(), {"lang": "en", "apply": "manual"})
        with open(os.path.join(self.data, "settings.json"), "w") as f:
            f.write("[1")
        self.assertEqual(settings_file.load()["apply"], "restart")


class DriveRoot(unittest.TestCase):
    def test_sel_path_escapes_only_a_trailing_backslash(self):
        self.assertIn(items_file.SEL_PATH, items_file.build([item(passPath=True)]))
        f = ctypes.windll.shell32.CommandLineToArgvW
        f.restype, n = ctypes.POINTER(ctypes.c_wchar_p), ctypes.c_int()
        for path in ("C:\\", "C:\\a b\\c.txt"):
            line = 'x "' + path + ("\\" if path.endswith("\\") else "") + '" -n'
            args = f(line, ctypes.byref(n))
            self.assertEqual([args[i] for i in range(n.value)], ["x", path, "-n"])


@unittest.skipUnless(HAS_SHELL, "Nilesoft Shell is not installed")
class RealParser(unittest.TestCase):
    """محلّل Shell الحقيقي على نسخة مؤقتة من إعداداته."""

    def test_accepts_good_and_names_the_bad_file(self):
        good = items_file.build([item(passPath=True), {"type": "menu", "title": "م", "children": [item()]}])
        self.assertEqual(shell_check.check({items_file.NAME: good.encode("utf-8-sig")}), [])
        errors = shell_check.check({items_file.NAME: b"item(title= (((\r\n"})
        self.assertTrue(errors and "ui-items.nss" in errors[0], errors)
        errors = shell_check.check({items_file.NAME: b"import 'imports/nope.nss'\r\n"})
        self.assertTrue(errors and "nope.nss" in errors[0] and "check-" not in errors[0], errors)

    def test_silence_is_not_success(self):
        with mock.patch.object(shell_check, "_run", lambda stage: []):
            self.assertIsNone(shell_check.check({}))


class ItemsCheck(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir, True)

    def touch(self, *parts):
        p = os.path.join(self.dir, *parts)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").close()
        return p

    def test_no_false_alarms(self):
        ok = self.touch("a b", "app.exe")
        for it in (item(cmd=ok), item(cmd=f'"{ok}"'), item(cmd=ok[:-4]), item(cmd="notepad"), item(cmd="notepad.exe"),
                   item(cmd=r"@sys.bin\nothing.exe"), item(cmd="@sel.path"), item(cmd=r"%NOPE%\x.exe"),
                   item(cmd="https://example.com/x"), item(cmd="ms-settings:display"), item(cmd="shell:startup"),
                   item(cmd=r"\\server\share\x.exe"), item(cmd=self.dir), item(cmd=ok + " /x"), item(cmd=""),
                   item(image="icon.copy"), item(image="[\\uE272, #22A7F2]"), item(image=ok + ",3"), item(image="x.ico"),
                   item(args=r'-o "C:\nope\out.txt"'), item(args=r"--file=C:\nope\a.py"), item(args='"@sel.path"'),
                   {"type": "sep"}):
            self.assertEqual(items_check.check([it]), [], it)

    @unittest.skipUnless(os.path.lexists(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WindowsApps\winget.exe")), "no alias")
    def test_store_alias_is_not_missing(self):
        alias = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WindowsApps\winget.exe")
        self.assertEqual(items_check.check([item(cmd=alias), item(cmd="winget")]), [])

    def test_moved_version_is_suggested_for_every_field(self):
        for v in ("9", "314", "33"):
            self.touch("Py" + v, "pythonw.exe")
        script, icon = self.touch("Py314", "lib", "idle.pyw"), self.touch("Py314", "idle.ico")
        old = os.path.join(self.dir, "Py315")
        tree = [{"type": "menu", "title": "m", "children": [{"type": "sep"}, item(
            cmd=old + r"\pythonw.exe", image=old + r"\idle.ico", args=f'"{old}\\lib\\idle.pyw" -x')]}]
        got = {p["field"]: p for p in items_check.check(tree)}
        self.assertEqual({p["index"] for p in got.values()}, {2})
        self.assertEqual(got["cmd"]["value"], self.dir + r"\Py314\pythonw.exe")
        self.assertEqual(got["image"]["value"], icon)
        self.assertEqual(got["args"]["value"], f'"{script}" -x')

    def test_missing_without_suggestion(self):
        got = items_check.check([item(cmd="no-such-program-xyz")])
        self.assertEqual([(p["field"], p["value"]) for p in got], [("cmd", None)])


class Import(unittest.TestCase):
    def doc(self, **kw):
        return {"format": "NilesoftShellUI", "version": 1, **kw}

    def test_round_trip(self):
        doc = self.doc(theme={"name": "x", "view": "view.small", "font": {"name": "Segoe UI", "size": 18},
                              "background": {"color": "#102030", "gradient": {"stop": [["0.0", "#102030"]]}},
                              "item": {"back": {"normal-disabled": "color.transparent"}}},
                       items=[{"type": "menu", "title": "م", "children": [
                           item(admin=True, hidden=True, cmd=r"@sys.bin\x.exe", args='"@sel.path"'), {"type": "sep"}]}],
                       menus={"goto": False}, hide=[{"find": "*A*", "hidden": False}, {"id": "copy", "hidden": True}])
        got = share_file.clean(json.loads(json.dumps(doc)))
        self.assertEqual(got, ({k: doc[k] for k in ("theme", "items", "menus", "hide")}, []))

    def test_bad_files(self):
        for doc in ([], {}, self.doc(), {"format": "NilesoftShellUI", "version": 2, "items": []},
                    {"format": "NilesoftShellUI", "version": True, "items": []},
                    self.doc(items={}),
                    self.doc(items=[item()] * 1001), self.doc(menus={"goto": 1}), self.doc(menus={"zzz": True}),
                    self.doc(hide=[{"find": 'a" vis=x'}]), self.doc(hide=[{"id": "Copy()"}]), self.doc(hide=[{}]),
                    self.doc(theme=[]), self.doc(theme={"a": "app.unload"}), self.doc(theme={"a b": 1}),
                    self.doc(theme={"font": {"name": "x@app.unload"}}), self.doc(theme={"a": "#12"}),
                    self.doc(theme={"a": None}), self.doc(theme={"a": 1e9})):
            with self.assertRaises(theme_file.AppError, msg=str(doc)[:90]):
                share_file.clean(doc)

    def test_bad_items_are_left_out_alone(self):
        for bad in (1, item(admin="yes"), item(title=5), item(where="nowhere"), item(title="a\nb"), item(title="it's"),
                    item(cmd="x" * 3000), item(hidden=True, title="@io.file.delete('x')"), item(title="@app.unload"),
                    item(cmd='@sel.path@if(1,"a")'), item(title="@sel.path(1)"), item(title="@@x"), item(cmd=""),
                    item(image=r"\\198.51.100.7\s\a.ico"), item(cmd="//host/s/a.exe"), item(image='"\\\\?\\UNC\\h\\a.ico"'),
                    item(cmd="a\u202egpj.exe")):
            got, skipped = share_file.clean(self.doc(items=[item(), {"type": "menu", "title": "m", "children": [bad]}]))
            self.assertEqual(got["items"], [item(), {"type": "menu", "title": "m", "children": []}], bad)
            self.assertEqual(len(skipped), 1, bad)

    def test_deep_menus_are_cut(self):
        deep = {"type": "menu", "title": "d", "children": []}
        for _ in range(20):
            deep = {"type": "menu", "title": "d", "children": [deep]}
        self.assertEqual(len(share_file.clean(self.doc(items=[deep]))[1]), 1)

    def test_hidden_draft_is_accepted(self):
        self.assertEqual(share_file.clean(self.doc(items=[item(cmd="", hidden=True)])), ({"items": [item(cmd="", hidden=True)]}, []))

    def test_unknown_fields_are_dropped(self):
        got = share_file.clean(self.doc(items=[item(evil="<img onerror=x>")], extra=1))
        self.assertEqual(got, ({"items": [item()]}, []))


@unittest.skipUnless(shutil.which("node"), "needs Node.js")
class Preview(unittest.TestCase):
    """أي العناصر تظهر في المعاينة: منطق preview.js نفسه في Node."""

    def test_what_appears(self):
        js = """
const it = (title, more) => ({ type: "item", title, where: "all", ...more }), sep = { type: "sep" };
const mine = [sep, it("a", { hidden: true }), it("py", { exts: "py, .TXT" }), sep, sep, it("shift", { shift: true }),
  { type: "menu", title: "m", where: "file", children: [it("d", { where: "dir" })] },
  { type: "menu", title: "none", where: "all", children: [it("x", { hidden: true })] }, it("top", { top: true }), sep];
const names = (ctx) => visibleItems(mine, ctx).map((e) => (e.sep ? "-" : e.label)).join();
const win = (hide) => previewEntries([], { place: "desktop" }, hide).map((e) => e.en).filter(Boolean);
console.log(JSON.stringify([names({ place: "file", ext: "txt" }), names({ place: "desktop", shift: true }),
  win([{ find: "*refresh*", hidden: true }, { find: "Past", hidden: true }, { find: "new*", hidden: false }])]));"""
        with open(os.path.join(ROOT, "preview.js"), encoding="utf-8") as f:
            out = subprocess.run(["node", "-"], input=f.read() + js, capture_output=True, encoding="utf-8", check=True).stdout
        file, desktop, windows = json.loads(out)
        self.assertEqual(file, "top,-,py,-,m")
        self.assertEqual(desktop, "top,-,shift")
        self.assertEqual(windows, ["View", "Sort by", "Paste", "New", "Display settings", "Personalize"])


class SetupScript(Sandbox):
    """سكربت المسؤول يُشغَّل هنا دون صلاحية المسؤول، على مجلد مؤقت."""

    def run_script(self, tamper):
        with open(os.path.join(self.shell, "shell.nss"), "wb") as f:
            f.write(b"original")
        os.remove(theme_file.nss_path("ui-theme.nss"))
        tmp = os.path.join(self.root, "it's tmp")
        os.makedirs(tmp)
        files = {n: n.encode() for n in ["shell.nss"] + setup_shell.FILES}
        for n, b in files.items():
            with open(os.path.join(tmp, n), "wb") as f:
                f.write(b"EVIL" if n == tamper else b)
        text = setup_shell.script(self.shell, tmp, files, setup_shell._sid())
        return subprocess.run([setup_shell._powershell(), "-NoProfile", "-EncodedCommand", setup_shell._encoded(text)],
                              capture_output=True).returncode

    def test_sets_up(self):
        kept = store._read(theme_file.nss_path("ui-items.nss"))
        self.assertEqual(self.run_script(None), 0)
        read = lambda *p: store._read(os.path.join(self.shell, *p))
        self.assertEqual((read("shell.nss"), read("shell.nss.bak")), (b"shell.nss", b"original"))
        self.assertEqual(read("imports", "ui-theme.nss"), b"ui-theme.nss")
        self.assertEqual(read("imports", "ui-items.nss"), kept)  # الموجود لا يُستبدل

    def test_refuses_a_swapped_file(self):
        for name in ("shell.nss", "ui-theme.nss"):
            with self.subTest(name):
                shutil.rmtree(os.path.join(self.root, "it's tmp"), True)
                self.assertEqual(self.run_script(name), 3)
                self.assertEqual(store._read(os.path.join(self.shell, "shell.nss")), b"original")
                self.assertFalse(os.path.exists(theme_file.nss_path("ui-theme.nss")))
                with open(theme_file.nss_path("ui-theme.nss"), "w"):
                    pass


if __name__ == "__main__":
    unittest.main()
