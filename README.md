<p align="center"><img src="assets/banner.svg" alt="Nilesoft Shell UI: make the Windows right-click menu yours" width="100%"></p>

<p align="center">
  <a href="https://github.com/alimwork85-web/NilesoftShellUI/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/alimwork85-web/NilesoftShellUI?style=flat-square&labelColor=24273a&color=f5bde6"></a>
  <a href="https://github.com/alimwork85-web/NilesoftShellUI/releases"><img alt="Downloads" src="https://img.shields.io/github/downloads/alimwork85-web/NilesoftShellUI/total?style=flat-square&labelColor=24273a&color=a6da95"></a>
  <img alt="Windows 10 and 11" src="https://img.shields.io/badge/Windows-10%20%7C%2011-8aadf4?style=flat-square&labelColor=24273a">
  <a href="https://nilesoft.org"><img alt="For Nilesoft Shell" src="https://img.shields.io/badge/for-Nilesoft%20Shell-c6a0f6?style=flat-square&labelColor=24273a"></a>
  <img alt="Interface: English and Arabic" src="https://img.shields.io/badge/UI-English%20%2B%20Arabic-eed49f?style=flat-square&labelColor=24273a">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-cad3f5?style=flat-square&labelColor=24273a"></a>
</p>

<p align="center">
An easy interface for customizing the Windows right-click menu with <a href="https://nilesoft.org">Nilesoft Shell</a>, without editing <code>.nss</code> files by hand.
</p>

<p align="center">
  <a href="https://github.com/alimwork85-web/NilesoftShellUI/releases/latest/download/NilesoftShellUI.exe"><img src="assets/readme/download-en.svg" width="300" alt="Download for Windows"></a>
</p>

<p align="center">
  <a href="#features-en">Features</a> · <a href="#start-en">Run it</a> · <a href="#setup-en">Setup</a> · <a href="#undo-en">Undo</a> · <a href="#privacy-en">Privacy</a> · <a href="#arabic"><b>العربية</b></a>
</p>

<p align="center"><img src="assets/demo.webp" alt="A short tour: picking a theme, adding an item, and fixing a moved program" width="100%"></p>

<a id="features-en"></a>
<h2><img src="assets/readme/features-en.svg" width="400" alt="What you can do"></h2>

<table>
<tr><td width="60"><img src="assets/readme/i-theme.svg" width="40" alt=""></td><td><b>Theme editor</b><br>Colors, opacity, effects (blur, acrylic), corners, font and shadow. Comes with <b>70 ready themes</b>: Tokyo Night, Gruvbox, Kanagawa, Everforest, Rosé Pine (dark and Dawn), One Dark, Dracula, Nord and more, plus 56 Catppuccin themes (4 flavors × 14 accents).</td></tr>
<tr><td width="60"><img src="assets/readme/i-preview.svg" width="40" alt=""></td><td><b>Interactive preview</b><br>Pick a place (file, folder, folder background, desktop) and see which of your items show there. Submenus open like the real menu.</td></tr>
<tr><td width="60"><img src="assets/readme/i-items.svg" width="40" alt=""></td><td><b>My items</b><br>Add programs and commands, with submenus and separators, and choose where they show and for which extensions. Hide an item without deleting it, double-click a name (or press F2) to rename it, and drag ⠿ to reorder or move it.</td></tr>
<tr><td width="60"><img src="assets/readme/i-missing.svg" width="40" alt=""></td><td><b>Missing files</b><br>Items whose program, icon or script no longer exists are marked, with a suggested new path when one is found. Nothing changes until you click.</td></tr>
<tr><td width="60"><img src="assets/readme/i-menus.svg" width="40" alt=""></td><td><b>Shell's ready menus</b><br>Show or hide Terminal, Go to, File manage, Taskbar and more.</td></tr>
<tr><td width="60"><img src="assets/readme/i-hide.svg" width="40" alt=""></td><td><b>Hide Windows items</b><br>Remove what you don't need from the menu.</td></tr>
<tr><td width="60"><img src="assets/readme/i-share.svg" width="40" alt=""></td><td><b>Import and export</b><br>All settings in one file. An imported file is checked, and you see every command before adding it. An exported file holds the paths of your programs, so look at it before sharing it.</td></tr>
<tr><td width="60"><img src="assets/readme/i-safe.svg" width="40" alt=""></td><td><b>Safe saving</b><br>One save covers all sections, with a backup before each save and one undo for all of them. Shell checks the new files in a separate copy first, so a rejected file never reaches your menu.</td></tr>
</table>

| Themes | Shell's ready menus |
|---|---|
| ![Theme editor](assets/screenshot-en.png) | ![Shell's ready menus](assets/screenshot-menus-en.png) |

<a id="start-en"></a>
<h2><img src="assets/readme/start-en.svg" width="400" alt="Download and run"></h2>

1. Install [Nilesoft Shell](https://nilesoft.org).
2. Download [`NilesoftShellUI.exe`](https://github.com/alimwork85-web/NilesoftShellUI/releases/latest) and double-click it. It needs no installation and no Python.
3. Click **Set up now** and accept the administrator prompt. This happens once.

> [!NOTE]
> Windows SmartScreen may warn about the EXE because it is not code-signed. Click **More info → Run anyway**, or run it from source.

**Requirements:** Windows 10 or 11, and Microsoft Edge, which ships with Windows. The app opens in its own Edge window, or in your default browser if Edge is missing.

**From source:** install [Python](https://www.python.org/downloads/) 3.8 or newer, clone the repository (`git clone https://github.com/alimwork85-web/NilesoftShellUI`) and double-click `app.pyw`. No extra packages needed.

The program keeps running while its window is open, even minimized, and exits when you close the window. If a "Lost connection to the program" message ever appears, close the window and open the app again.

<a id="setup-en"></a>
<h2><img src="assets/readme/setup-en.svg" width="400" alt="What setup does"></h2>

Shell's folder in `Program Files` needs administrator rights to write, so setup asks for them once. Then it:

- backs up the original `shell.nss` as `shell.nss.bak`;
- creates the app's files in `imports` (`ui-theme.nss`, `ui-hide.nss`, `ui-menus.nss`, `ui-items.nss`) and gives your account modify rights on **those files only**;
- links them in `shell.nss` in place of the original theme and ready-menu lines. The first theme file is a copy of your current theme, so the menu looks the same.

After that the app saves without administrator rights.

<a id="apply-en"></a>
<h2><img src="assets/readme/apply-en.svg" width="400" alt="Applying changes"></h2>

By default each save restarts Explorer: the taskbar disappears for a few seconds and open folder windows close.

> [!TIP]
> To avoid that, choose **Options → I'll apply it myself, without a restart**. After saving, hold `Ctrl` and right-click the desktop, and Shell reads the new settings.

<a id="undo-en"></a>
<h2><img src="assets/readme/undo-en.svg" width="400" alt="Undo everything"></h2>

Copy `shell.nss.bak` over `shell.nss` in Shell's folder (as administrator), then restart Explorer. You can also delete the `imports\ui-*.nss` files. Backups and app settings are kept in `%APPDATA%\NilesoftShellUI`.

<a id="privacy-en"></a>
<h2><img src="assets/readme/privacy-en.svg" width="400" alt="Privacy"></h2>

Everything runs on your machine: a local server on `127.0.0.1`, protected by a random token on every run. Nothing is sent to the internet.

<a id="credits-en"></a>
<h2><img src="assets/readme/credits-en.svg" width="400" alt="Credits and license"></h2>

- The Catppuccin themes come from [catppuccin/nilesoft-shell](https://github.com/catppuccin/nilesoft-shell) under the MIT License. Thanks to the [Catppuccin](https://github.com/catppuccin) team.
- The Tokyo Night, Gruvbox, Kanagawa, Everforest, Rosé Pine and One Dark themes are built from the colors of the original MIT-licensed palettes. Thanks to their authors.
- [Nilesoft Shell](https://nilesoft.org) draws the menu. This app is only an interface for it and is not affiliated with Nilesoft.

[MIT](LICENSE) © 2026 Ali Alhumedi. The Catppuccin themes stay under their own license, © 2021 Catppuccin.

<br>

<a id="arabic"></a>

<div dir="rtl">

<p align="center" dir="rtl"><b>واجهة Nilesoft Shell UI بالعربية</b><br>
واجهة سهلة لتخصيص قائمة الزر الأيمن في Windows عبر <a href="https://nilesoft.org">Nilesoft Shell</a>، دون تحرير ملفات <code>.nss</code> بيدك.</p>

<p align="center">
  <a href="https://github.com/alimwork85-web/NilesoftShellUI/releases/latest/download/NilesoftShellUI.exe"><img src="assets/readme/download-ar.svg" width="300" alt="نزّل التطبيق لـ Windows"></a>
</p>

<p align="center">
  <a href="#features-ar">المميزات</a> · <a href="#start-ar">التشغيل</a> · <a href="#setup-ar">الإعداد</a> · <a href="#undo-ar">التراجع</a> · <a href="#privacy-ar">الخصوصية</a>
</p>

<a id="features-ar"></a>
<h2 align="right"><img src="assets/readme/features-ar.svg" width="400" alt="ماذا يمكنك أن تفعل؟"></h2>

<table>
<tr><td width="60"><img src="assets/readme/i-theme.svg" width="40" alt=""></td><td><b>محرر الثيم</b><br>الألوان، والشفافية، والتأثيرات (Blur وAcrylic)، والحواف، والخط، والظل. ومعه <b>70 ثيمًا جاهزًا</b>: Tokyo Night وGruvbox وKanagawa وEverforest وRosé Pine (داكن وDawn) وOne Dark وDracula وNord وغيرها، و56 ثيمًا من Catppuccin (4 نكهات × 14 لونًا).</td></tr>
<tr><td width="60"><img src="assets/readme/i-preview.svg" width="40" alt=""></td><td><b>معاينة تفاعلية</b><br>اختر المكان (ملف، مجلد، خلفية مجلد، سطح المكتب) لترى أي عناصرك يظهر فيه، وتُفتح القوائم الفرعية كما في القائمة الحقيقية.</td></tr>
<tr><td width="60"><img src="assets/readme/i-items.svg" width="40" alt=""></td><td><b>عناصري الخاصة</b><br>أضف برامج وأوامر، وقوائم فرعية وفواصل، وحدّد أين تظهر ولأي امتدادات. أخفِ عنصرًا دون حذفه، وانقر مرتين على الاسم (أو اضغط F2) لتغييره، واسحب من ⠿ للترتيب أو النقل.</td></tr>
<tr><td width="60"><img src="assets/readme/i-missing.svg" width="40" alt=""></td><td><b>الملفات المفقودة</b><br>يعلّم التطبيق العنصر الذي اختفى برنامجه أو أيقونته أو سكربته، ويقترح المسار الجديد إن وجده. لا يتغير شيء حتى تضغط.</td></tr>
<tr><td width="60"><img src="assets/readme/i-menus.svg" width="40" alt=""></td><td><b>قوائم Shell الجاهزة</b><br>أظهر أو أخفِ Terminal وGo to وFile manage وTaskbar وغيرها.</td></tr>
<tr><td width="60"><img src="assets/readme/i-hide.svg" width="40" alt=""></td><td><b>إخفاء عناصر Windows</b><br>أزل من القائمة ما لا تحتاجه.</td></tr>
<tr><td width="60"><img src="assets/readme/i-share.svg" width="40" alt=""></td><td><b>استيراد وتصدير</b><br>كل الإعدادات في ملف واحد. يفحص التطبيق الملف المستورد، ويعرض عليك كل أمر قبل إضافته. الملف المصدَّر يحوي مسارات برامجك، فراجعه قبل أن تشاركه.</td></tr>
<tr><td width="60"><img src="assets/readme/i-safe.svg" width="40" alt=""></td><td><b>حفظ آمن</b><br>حفظ واحد لكل الأقسام، ونسخة احتياطية قبل كل حفظ، وتراجع واحد عنها كلها. ويفحص Shell الملفات الجديدة في نسخة منفصلة أولًا، فلا يصل ملف مرفوض إلى قائمتك.</td></tr>
</table>

| محرر الثيم | عناصري الخاصة |
|---|---|
| ![محرر الثيم](assets/screenshot-ar.png) | ![عناصري الخاصة](assets/screenshot-items-ar.png) |

<a id="start-ar"></a>
<h2 align="right"><img src="assets/readme/start-ar.svg" width="400" alt="التنزيل والتشغيل"></h2>

1. ثبّت [Nilesoft Shell](https://nilesoft.org).
2. نزّل [`NilesoftShellUI.exe`](https://github.com/alimwork85-web/NilesoftShellUI/releases/latest) وانقر عليه نقرتين. لا يحتاج تثبيتًا ولا Python.
3. اضغط **«إعداد الآن»** ووافق على نافذة صلاحية المسؤول. يحدث هذا مرة واحدة.

> **ملاحظة:** قد يحذّر SmartScreen من الملف لأنه غير موقّع رقميًا. اضغط **«مزيد من المعلومات»** ثم **«تشغيل على أي حال»**، أو شغّله من الكود.

**المتطلبات:** Windows 10 أو 11، ومتصفح Microsoft Edge الموجود في Windows أصلًا. يفتح التطبيق فيه نافذة مستقلة، وإن لم يجده يفتح في المتصفح الافتراضي.

**من الكود:** ثبّت [Python](https://www.python.org/downloads/) 3.8 أو أحدث، وانسخ المستودع (`git clone https://github.com/alimwork85-web/NilesoftShellUI`)، ثم انقر نقرتين على `app.pyw`. لا يحتاج أي حزمة إضافية.

يبقى البرنامج يعمل ما دامت نافذته مفتوحة ولو كانت مصغّرة، ويتوقف عند إغلاقها. إن ظهرت رسالة «انقطع الاتصال بالبرنامج» فأغلق النافذة وافتح التطبيق من جديد.

<a id="setup-ar"></a>
<h2 align="right"><img src="assets/readme/setup-ar.svg" width="400" alt="ماذا يفعل الإعداد؟"></h2>

مجلد Shell داخل `Program Files` لا يُكتب إلا بصلاحية المسؤول، لذلك يطلبها الإعداد مرة واحدة فقط، ثم:

- يحفظ نسخة من `shell.nss` الأصلي باسم `shell.nss.bak`.
- ينشئ ملفات الواجهة في `imports`، وهي `ui-theme.nss` و`ui-hide.nss` و`ui-menus.nss` و`ui-items.nss`، ويعطي حسابك صلاحية التعديل عليها **وحدها**.
- يربطها في `shell.nss` مكان السطور الأصلية للثيم وقوائم Shell الجاهزة. ملف الثيم الأول نسخة من ثيمك الحالي، فلا يتغير شكل القائمة.

بعد ذلك يحفظ التطبيق تغييراتك دون صلاحية المسؤول.

<a id="apply-ar"></a>
<h2 align="right"><img src="assets/readme/apply-ar.svg" width="400" alt="تطبيق التغييرات"></h2>

كل حفظ يعيد تشغيل Explorer تلقائيًا: يختفي شريط المهام لثوانٍ، وتُغلق نوافذ المجلدات المفتوحة.

> **نصيحة:** لتجنب ذلك اختر **خيارات ← سأطبّقه بنفسي دون إعادة تشغيل**. بعد الحفظ اضغط `Ctrl` مع الزر الأيمن على سطح المكتب، فيقرأ Shell الإعدادات الجديدة.

<a id="undo-ar"></a>
<h2 align="right"><img src="assets/readme/undo-ar.svg" width="400" alt="التراجع الكامل"></h2>

انسخ `shell.nss.bak` فوق `shell.nss` في مجلد Shell (بصلاحية المسؤول)، ثم أعد تشغيل Explorer. يمكنك أيضًا حذف ملفات <code dir="ltr">imports\ui-*.nss</code>. النسخ الاحتياطية وإعدادات التطبيق محفوظة في <code dir="ltr">%APPDATA%\NilesoftShellUI</code>.

<a id="privacy-ar"></a>
<h2 align="right"><img src="assets/readme/privacy-ar.svg" width="400" alt="الخصوصية"></h2>

التطبيق يعمل على جهازك فقط: خادم محلي على `127.0.0.1` محمي برمز عشوائي في كل تشغيل، ولا يرسل أي بيانات إلى الإنترنت.

<a id="credits-ar"></a>
<h2 align="right"><img src="assets/readme/credits-ar.svg" width="400" alt="الشكر والرخصة"></h2>

- ثيمات Catppuccin مأخوذة من مشروع [catppuccin/nilesoft-shell](https://github.com/catppuccin/nilesoft-shell) برخصة MIT. شكرًا لفريق [Catppuccin](https://github.com/catppuccin).
- ثيمات Tokyo Night وGruvbox وKanagawa وEverforest وRosé Pine وOne Dark مبنية من ألوان مجموعاتها الأصلية المرخّصة بـ MIT. شكرًا لأصحابها.
- [Nilesoft Shell](https://nilesoft.org) هو البرنامج الذي يرسم القائمة. هذا التطبيق واجهة له فقط، وليس تابعًا لـ Nilesoft.

الرخصة: [MIT](LICENSE) © 2026 Ali Alhumedi. وتبقى ثيمات Catppuccin تحت رخصتها، © 2021 Catppuccin.

</div>
