<p align="center"><img src="assets/banner.svg" alt="Nilesoft Shell UI" width="100%"></p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-cba6f7?style=flat-square"></a>
  <img alt="Windows 10/11" src="https://img.shields.io/badge/Windows-10%20%7C%2011-89b4fa?style=flat-square&logo=windows11&logoColor=white">
  <img alt="Python 3.8+" src="https://img.shields.io/badge/Python-3.8%2B-f9e2af?style=flat-square&logo=python&logoColor=black">
  <a href="https://nilesoft.org"><img alt="For Nilesoft Shell" src="https://img.shields.io/badge/for-Nilesoft%20Shell-a6e3a1?style=flat-square"></a>
  <img alt="Arabic + English" src="https://img.shields.io/badge/UI-Arabic%20%2B%20English-f5c2e7?style=flat-square">
  <a href="https://github.com/alimwork85-web/NilesoftShellUI/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/alimwork85-web/NilesoftShellUI?style=flat-square&color=fab387"></a>
</p>

<p align="center">
An easy English/Arabic interface for customizing the Windows right-click menu with <a href="https://nilesoft.org">Nilesoft Shell</a>, without editing <code>.nss</code> files by hand.<br>
واجهة سهلة بالإنجليزية والعربية لتخصيص قائمة الزر الأيمن في Windows عبر Nilesoft Shell، دون تحرير ملفات <code>.nss</code> بيدك.
</p>

<p align="center"><a href="#العربية">العربية</a></p>

## Screenshots

| Theme editor | Shell's ready menus |
|---|---|
| ![Theme editor](assets/screenshot-en.png) | ![Shell's ready menus](assets/screenshot-menus-en.png) |

## Features

- **Interactive preview:** pick a place (file, folder, folder background, desktop) and see which of your items show there. Submenus open like the real menu.
- **Theme editor:** colors, opacity, effects (blur, acrylic), corners, font and shadow.
- **70 ready themes:** Tokyo Night, Gruvbox, Kanagawa, Everforest, Rosé Pine (dark and Dawn), One Dark, Dracula, Nord and more, plus 56 Catppuccin themes (4 flavors × 14 accents).
- **My items:** add programs and commands to the menu, with submenus and separators, and choose where they show (files, folders, desktop...) and for which extensions. The full tree is shown with submenus: add straight into any submenu, hide an item without deleting it, double-click a name (or press F2) to rename it, drag ⠿ to reorder or move between submenus, and fold all submenus with one button.
- **Missing files:** items whose program, icon or script no longer exists are marked, with a suggested new path when one is found. Nothing changes until you click.
- **Hide Windows items** you don't need from the menu.
- **Shell's ready menus:** show or hide Terminal, Go to, File manage, Taskbar and more.
- **One-click setup** on first run.
- **Import and export** all settings as one file. An imported file is checked, and you see every command before adding it. An exported file holds the paths of your programs, so look at it before sharing it.
- **Safety:** one save covers all sections, with a backup before each save and one undo for all of them. Shell checks the new files in a separate copy first, so a rejected file never reaches your menu.

## Requirements

- Windows 10 or 11.
- [Nilesoft Shell](https://nilesoft.org) installed.
- Microsoft Edge, which ships with Windows. The app opens in its own Edge window, or in your default browser if Edge is missing.
- Only if you run from source: [Python](https://www.python.org/downloads/) 3.8 or newer. No extra packages needed.

## Running

**Easiest:** download `NilesoftShellUI.exe` from the [latest release](https://github.com/alimwork85-web/NilesoftShellUI/releases/latest) and double-click it. No install and no Python needed.

**From source:** clone the repository (`git clone https://github.com/alimwork85-web/NilesoftShellUI`) and double-click `app.pyw`.

On first run a **"Set up now"** bar appears. Click it and accept the administrator prompt.

The program keeps running while its window is open, even minimized, and exits when you close the window. If a "Lost connection to the program" message ever appears, close the window and open the app again.

### What setup does

Shell's folder in `Program Files` needs administrator rights to write, so setup asks for them once. Then it:

- backs up the original `shell.nss` as `shell.nss.bak`;
- creates the app's files in `imports` (`ui-theme.nss`, `ui-hide.nss`, `ui-menus.nss`, `ui-items.nss`) and gives your account modify rights on **those files only**;
- links them in `shell.nss` in place of the original theme and ready-menu lines. The first theme file is a copy of your current theme, so the menu looks the same.

After that the app saves without administrator rights.

### Applying changes

By default each save restarts Explorer: the taskbar disappears for a few seconds and open folder windows close.

To avoid that, choose **Options → I'll apply it myself, without a restart**. After saving, hold `Ctrl` and right-click the desktop, and Shell reads the new settings.

### Undo everything

Copy `shell.nss.bak` over `shell.nss` in Shell's folder (as administrator), then restart Explorer. You can also delete the `imports\ui-*.nss` files. Backups and app settings are kept in `%APPDATA%\NilesoftShellUI`.

## Privacy

Everything runs on your machine: a local server on `127.0.0.1`, protected by a random token on every run. Nothing is sent to the internet.

## Credits

- The Catppuccin themes come from [catppuccin/nilesoft-shell](https://github.com/catppuccin/nilesoft-shell) under the MIT License. Thanks to the [Catppuccin](https://github.com/catppuccin) team.
- The Tokyo Night, Gruvbox, Kanagawa, Everforest, Rosé Pine and One Dark themes are built from the colors of the original MIT-licensed palettes. Thanks to their authors.
- [Nilesoft Shell](https://nilesoft.org) draws the menu. This app is only an interface for it and is not affiliated with Nilesoft.

## License

[MIT](LICENSE) © 2026 Ali Alhumedi. The Catppuccin themes stay under their own license, © 2021 Catppuccin.

---

<a id="العربية"></a>

<div dir="rtl">

## صور

| محرر الثيم | عناصري الخاصة |
|---|---|
| ![محرر الثيم](assets/screenshot-ar.png) | ![عناصري الخاصة](assets/screenshot-items-ar.png) |

## المميزات

- **معاينة تفاعلية:** اختر المكان (ملف، مجلد، خلفية مجلد، سطح المكتب) لترى أي عناصرك يظهر فيه، وتُفتح القوائم الفرعية كما في القائمة الحقيقية.
- **محرر الثيم:** الألوان، والشفافية، والتأثيرات (Blur وAcrylic)، والحواف، والخط، والظل.
- **70 ثيمًا جاهزًا:** Tokyo Night وGruvbox وKanagawa وEverforest وRosé Pine (داكن وDawn) وOne Dark وDracula وNord وغيرها، و56 ثيمًا من Catppuccin (4 نكهات × 14 لونًا).
- **عناصري الخاصة:** أضف برامج وأوامر إلى القائمة، وقوائم فرعية وفواصل، وحدّد أين تظهر (الملفات، المجلدات، سطح المكتب...) ولأي امتدادات. تظهر الشجرة كاملة بقوائمها الفرعية: أضف داخل أي قائمة فرعية مباشرة، وأخفِ عنصرًا دون حذفه، وانقر مرتين على الاسم (أو اضغط F2) لتغييره، واسحب من ⠿ للترتيب أو النقل بين القوائم، واطوِ كل القوائم الفرعية بزر واحد.
- **الملفات المفقودة:** يعلّم التطبيق العنصر الذي اختفى برنامجه أو أيقونته أو سكربته، ويقترح المسار الجديد إن وجده. لا يتغير شيء حتى تضغط.
- **إخفاء عناصر Windows** التي لا تحتاجها من القائمة.
- **قوائم Shell الجاهزة:** أظهر أو أخفِ Terminal وGo to وFile manage وTaskbar وغيرها.
- **إعداد بنقرة واحدة** عند أول تشغيل.
- **تصدير واستيراد** كل الإعدادات في ملف واحد. يفحص التطبيق الملف المستورد، ويعرض عليك كل أمر قبل إضافته. الملف المصدَّر يحوي مسارات برامجك، فراجعه قبل أن تشاركه.
- **أمان:** حفظ واحد لكل الأقسام، ونسخة احتياطية قبل كل حفظ، وتراجع واحد عنها كلها. ويفحص Shell الملفات الجديدة في نسخة منفصلة أولًا، فلا يصل ملف مرفوض إلى قائمتك.

## المتطلبات

- Windows 10 أو 11.
- [Nilesoft Shell](https://nilesoft.org) مثبّت.
- متصفح Microsoft Edge، وهو موجود في Windows أصلًا. التطبيق يفتح فيه نافذة مستقلة، وإن لم يجده يفتح في المتصفح الافتراضي.
- عند التشغيل من الكود فقط: [Python](https://www.python.org/downloads/) 3.8 أو أحدث. لا يحتاج أي حزمة إضافية.

## التشغيل

**الأسهل:** نزّل `NilesoftShellUI.exe` من [آخر إصدار](https://github.com/alimwork85-web/NilesoftShellUI/releases/latest) وانقر عليه نقرتين. لا يحتاج تثبيتًا ولا Python.

**من الكود:** انسخ المستودع (`git clone https://github.com/alimwork85-web/NilesoftShellUI`) وانقر نقرتين على `app.pyw`.

في أول تشغيل يظهر شريط **«إعداد الآن»**. اضغطه ووافق على نافذة صلاحية المسؤول.

يبقى البرنامج يعمل ما دامت نافذته مفتوحة ولو كانت مصغّرة، ويتوقف عند إغلاقها. إن ظهرت رسالة «انقطع الاتصال بالبرنامج» فأغلق النافذة وافتح التطبيق من جديد.

### ماذا يفعل الإعداد؟

مجلد Shell داخل `Program Files` لا يُكتب إلا بصلاحية المسؤول، لذلك يطلبها الإعداد مرة واحدة فقط، ثم:

- يحفظ نسخة من `shell.nss` الأصلي باسم `shell.nss.bak`.
- ينشئ ملفات الواجهة في `imports`، وهي `ui-theme.nss` و`ui-hide.nss` و`ui-menus.nss` و`ui-items.nss`، ويعطي حسابك صلاحية التعديل عليها **وحدها**.
- يربطها في `shell.nss` مكان السطور الأصلية للثيم وقوائم Shell الجاهزة. ملف الثيم الأول نسخة من ثيمك الحالي، فلا يتغير شكل القائمة.

بعد ذلك يحفظ التطبيق تغييراتك دون صلاحية المسؤول.

### تطبيق التغييرات

كل حفظ يعيد تشغيل Explorer تلقائيًا: يختفي شريط المهام لثوانٍ، وتُغلق نوافذ المجلدات المفتوحة.

لتجنب ذلك اختر **خيارات ← سأطبّقه بنفسي دون إعادة تشغيل**. بعد الحفظ اضغط `Ctrl` مع الزر الأيمن على سطح المكتب، فيقرأ Shell الإعدادات الجديدة.

### التراجع الكامل

انسخ `shell.nss.bak` فوق `shell.nss` في مجلد Shell (بصلاحية المسؤول)، ثم أعد تشغيل Explorer. يمكنك أيضًا حذف ملفات `imports\ui-*.nss`. النسخ الاحتياطية وإعدادات التطبيق محفوظة في `%APPDATA%\NilesoftShellUI`.

## الخصوصية

التطبيق يعمل على جهازك فقط: خادم محلي على `127.0.0.1` محمي برمز عشوائي في كل تشغيل، ولا يرسل أي بيانات إلى الإنترنت.

## شكر وتقدير

- ثيمات Catppuccin مأخوذة من مشروع [catppuccin/nilesoft-shell](https://github.com/catppuccin/nilesoft-shell) برخصة MIT. شكرًا لفريق [Catppuccin](https://github.com/catppuccin).
- ثيمات Tokyo Night وGruvbox وKanagawa وEverforest وRosé Pine وOne Dark مبنية من ألوان مجموعاتها الأصلية المرخّصة بـ MIT. شكرًا لأصحابها.
- [Nilesoft Shell](https://nilesoft.org) هو البرنامج الذي يرسم القائمة. هذا التطبيق واجهة له فقط، وليس تابعًا لـ Nilesoft.

## الرخصة

[MIT](LICENSE) © 2026 Ali Alhumedi. وتبقى ثيمات Catppuccin تحت رخصتها، © 2021 Catppuccin.

</div>
