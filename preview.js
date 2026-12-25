// المعاينة التفاعلية: أي عناصر المستخدم تظهر في سياق معيّن، ورسمها مع قوائمها الفرعية.
// القواعد مأخوذة من سلوك Shell 1.9.18: خلفية المجلد تشمل سطح المكتب، والقائمة الفرعية
// التي لا ينطبق شيء داخلها تبقى ظاهرة وفارغة، أما التي بلا عناصر أصلًا فتختفي.
const PLACES = { all: ["file", "dir", "back", "desktop"], file: ["file"], dir: ["dir"],
  folder: ["dir", "back", "desktop"], back: ["back", "desktop"], desktop: ["desktop"] };

function extList(text) {
  return String(text || "").toLowerCase().split(/[\s,;|]+/).filter(Boolean).map((e) => e.replace(/^\.?/, "."));
}
// ctx: { place: "file" | "dir" | "back" | "desktop", ext: "py", shift: bool }
function appears(it, ctx) {
  if (it.hidden) return false;
  if (it.type === "sep") return true;
  if (!PLACES[it.where || "all"].includes(ctx.place) || (it.shift && !ctx.shift)) return false;
  const exts = extList(it.exts);
  return !exts.length || (ctx.place === "file" && exts.includes(extList(ctx.ext)[0]));
}
function visibleItems(list, ctx) {
  const out = list.filter((it) => appears(it, ctx) && !(it.type === "menu" && !(it.children || []).some((c) => !c.hidden)))
    .map((it) => ({ sep: it.type === "sep", label: it.title, top: !!it.top,
      children: it.type === "menu" ? visibleItems(it.children, ctx) : null }));
  return trimSeps([...out.filter((e) => e.top), ...out.filter((e) => !e.top)]);
}
function trimSeps(list) {
  const out = list.filter((e, i) => !e.sep || (i > 0 && !list[i - 1].sep));
  while (out.length && out[out.length - 1].sep) out.pop();
  return out;
}

const ICONS = {
  open: '<path d="M4 6h6l2 2h8v11H4z"/><path d="M4 11h16" class="ac"/>',
  cut: '<circle cx="7" cy="18" r="2.5"/><circle cx="17" cy="18" r="2.5"/><path d="M8.5 16L16 4M15.5 16L8 4" class="ac"/>',
  copy: '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M4 16V6a2 2 0 0 1 2-2h10" class="ac"/>',
  del: '<path d="M6 7l1 13h10l1-13"/><path d="M4 7h16M9 7V4h6v3" class="ac"/>',
  props: '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 8h6M9 12h6M9 16h3" class="ac"/>',
  view: '<rect x="4" y="4" width="7" height="7" rx="1.5"/><rect x="13" y="4" width="7" height="7" rx="1.5"/><rect x="4" y="13" width="7" height="7" rx="1.5"/><rect x="13" y="13" width="7" height="7" rx="1.5" class="ac"/>',
  sort: '<path d="M7 4v16M3 8l4-4 4 4"/><path d="M17 20V4M13 16l4 4 4-4" class="ac"/>',
  refresh: '<path d="M20 12a8 8 0 1 1-2.3-5.7M20 4v5h-5"/>',
  dev: '<path d="M9 7l-5 5 5 5M15 7l5 5-5 5"/><path d="M13 5l-2 14" class="ac"/>',
  paste: '<rect x="6" y="5" width="12" height="16" rx="2"/><path d="M9 3h6v4H9z"/>',
  term: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M7 10l3 2-3 2M12 15h5" class="ac"/>',
  new: '<circle cx="12" cy="12" r="9"/><path d="M12 8v8M8 12h8"/>',
  display: '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/><circle cx="18" cy="17" r="3" class="ac"/>',
  brush: '<path d="M14 4l6 6-8 8H6v-6z"/><path d="M4 20l2-2" class="ac"/>',
  large: '<rect x="4" y="5" width="16" height="11" rx="2"/><path d="M3 19h18"/>',
  small: '<rect x="4" y="4" width="7" height="7" rx="1.5"/><rect x="13" y="4" width="7" height="7" rx="1.5"/><rect x="4" y="13" width="7" height="7" rx="1.5"/><rect x="13" y="13" width="7" height="7" rx="1.5"/>',
  arrange: '<rect x="5" y="5" width="14" height="14" rx="2"/><path d="M9 12h6"/>',
};
// عناصر Windows النموذجية: [أيقونة، عربي، إنجليزي، خيارات]. "mine" مكان عناصر المستخدم
const V = (icon, ar, en, more) => ({ icon, ar, en, ...more });
const VIEW = V("view", "عرض", "View", { children: [
  V("large", "أيقونات كبيرة", "Large icons"), V(null, "أيقونات متوسطة", "Medium icons", { checked: true }),
  V("small", "أيقونات صغيرة", "Small icons"), { sep: true },
  V("arrange", "ترتيب الأيقونات تلقائيًا", "Auto arrange icons", { disabled: true })] });
const BACK = [VIEW, V("sort", "فرز حسب", "Sort by", { children: [
  V(null, "الاسم", "Name", { checked: true }), V(null, "الحجم", "Size"), V(null, "تاريخ التعديل", "Date modified")] }),
  V("refresh", "تحديث", "Refresh"), { sep: true }, "mine", { sep: true }, V("paste", "لصق", "Paste", { disabled: true }),
  V("new", "جديد", "New", { children: [V("open", "مجلد", "Folder"), V("props", "مستند نصي", "Text document")] }), { sep: true }];
const PROPS = V("props", "خصائص", "Properties");
const FILE = [V("open", "فتح", "Open"), { sep: true }, "mine", { sep: true }, V("cut", "قص", "Cut"), V("copy", "نسخ", "Copy"),
  V("del", "حذف", "Delete"), { sep: true }, PROPS];
const WINDOWS = {
  file: FILE,
  dir: [FILE[0], V("term", "فتح في Terminal", "Open in Terminal"), ...FILE.slice(1)],
  back: [...BACK, PROPS],
  desktop: [...BACK, V("display", "إعدادات العرض", "Display settings"), V("brush", "تخصيص", "Personalize")],
};
// نمط الإخفاء كما في Shell: النجمة أي نص، وحالة الأحرف لا تهم
function hiddenBy(hide, e) {
  const names = [e.ar, e.en].filter(Boolean).map((s) => s.toLowerCase());
  return hide.some((h) => h.hidden && h.find && names.some((n) => {
    const p = h.find.toLowerCase(), s = p.replace(/^\*|\*$/g, "");
    return p.startsWith("*") ? (p.endsWith("*") ? n.includes(s) : n.endsWith(s)) : p.endsWith("*") ? n.startsWith(s) : n === s;
  }));
}
function previewEntries(items, ctx, hide = []) {
  const mine = visibleItems(items, ctx);
  return trimSeps([...mine.filter((e) => e.top), ...(mine.some((e) => e.top) ? [{ sep: true }] : []),
    ...WINDOWS[ctx.place].flatMap((e) => e === "mine" ? mine.filter((x) => !x.top) : hiddenBy(hide, e) ? [] : [e])]);
}

// ---------- الرسم ----------
// stage: الإطار، وinner: داخله القوائم بقياسها الحقيقي ثم تُصغَّر معًا حتى تتسع
class MenuPreview {
  constructor(stage, label) {
    this.stage = stage; this.label = label; this.levels = [];
    this.inner = stage.appendChild(document.createElement("div"));
    this.inner.className = "pvinner";
    stage.addEventListener("keydown", (e) => this.key(e));
    new ResizeObserver(() => this.fit()).observe(stage);
  }
  // openPath: القوائم المفتوحة قبل إعادة الرسم، لتبقى مفتوحة أثناء تعديل عنصر
  show(entries, emptyText) {
    const openPath = this.levels.slice(1).map((l) => l.from);
    this.emptyText = emptyText;
    this.rtl = getComputedStyle(this.stage).direction === "rtl";  // قائمة Windows العربية معكوسة
    this.inner.replaceChildren(); this.levels = [];
    this.add(entries, -1);
    openPath.every((i, d) => {
      const row = this.levels[d].rows[i];
      if (!row || !row.entry.children) return false;
      this.open(d, i); return true;
    });
    this.fit();
  }
  add(entries, from) {
    const level = this.levels.length;
    const el = document.createElement("div");
    el.className = "pv"; el.setAttribute("role", "menu");
    const rows = [];
    entries.forEach((entry) => {
      const row = document.createElement("div");
      if (entry.sep) { row.className = "sep"; row.setAttribute("role", "separator"); el.appendChild(row); return; }
      row.className = "it" + (entry.disabled ? " dis" : ""); row.entry = entry;
      row.setAttribute("role", "menuitem"); row.tabIndex = level === 0 && !rows.length ? 0 : -1;
      if (entry.disabled) row.setAttribute("aria-disabled", "true");
      if (entry.children) { row.setAttribute("aria-haspopup", "menu"); row.setAttribute("aria-expanded", "false"); }
      const ic = document.createElement("span");
      ic.className = "ic" + (entry.checked ? " sym" : "");
      const icon = entry.icon || (entry.children && !entry.ar ? "dev" : null);
      if (entry.checked) ic.textContent = "●";
      else if (icon) ic.innerHTML = `<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">${ICONS[icon]}</svg>`;
      const lbl = document.createElement("span");
      lbl.className = "lbl"; lbl.appendChild(document.createElement("bdi")).textContent = this.label(entry);
      const sym = document.createElement("span");
      sym.className = "sym"; sym.textContent = entry.children ? (this.rtl ? "‹" : "›") : "";
      row.append(ic, lbl, sym);
      const i = rows.push(row) - 1;
      row.addEventListener("pointerenter", (e) => {
        if (e.pointerType !== "mouse") return;
        clearTimeout(this.timer);
        this.timer = setTimeout(() => (entry.children ? this.open(level, i) : this.close(level + 1)), 120);
      });
      row.addEventListener("click", () => {
        clearTimeout(this.timer);
        const shut = row.getAttribute("aria-expanded") === "true" && row.byClick;
        this.close(level + 1);
        if (entry.children && !shut) { this.open(level, i); row.byClick = true; }
      });
      el.appendChild(row);
    });
    if (!rows.length) {
      const p = document.createElement("div");
      p.className = "it dis"; p.textContent = this.emptyText; el.appendChild(p);
    }
    this.inner.appendChild(el);
    this.levels.push({ el, rows, from });
  }
  open(level, i) {
    const row = this.levels[level].rows[i];
    if (this.levels[level + 1] && this.levels[level + 1].from === i) return;
    this.close(level + 1);
    row.setAttribute("aria-expanded", "true"); row.classList.add("sel");
    this.add(row.entry.children, i);
    this.place(level + 1);
    this.fit();
  }
  close(level) {
    while (this.levels.length > level && this.levels.length > 1) {
      const { el, from } = this.levels.pop();
      const row = this.levels[this.levels.length - 1].rows[from];
      const focused = el.contains(document.activeElement);
      el.remove();
      row.setAttribute("aria-expanded", "false"); row.classList.remove("sel"); row.byClick = false;
      if (focused) this.focus(row);
    }
  }
  // بجانب الأم إن اتسع المكان، وإلا تحت سطرها مزاحة إلى حافة الإطار
  place(level) {
    const { el, from } = this.levels[level], up = this.levels[level - 1], row = up.rows[from];
    const width = this.width / this.scale, top = up.el.offsetTop + row.offsetTop;
    const start = this.rtl ? this.inner.clientWidth - up.el.offsetLeft - up.el.offsetWidth : up.el.offsetLeft;
    const beside = start + up.el.offsetWidth - 3;
    const fits = beside + el.offsetWidth <= width;
    el.style.insetInlineStart = (fits ? beside : Math.max(0, width - el.offsetWidth)) + "px";
    el.style.top = (fits ? top : top + row.offsetHeight) + "px";
  }
  fit() {
    if (!this.levels.length || !this.stage.clientWidth) return;
    const cs = getComputedStyle(this.stage), pad = parseFloat(cs.paddingTop) * 2;
    this.width = this.stage.clientWidth - parseFloat(cs.paddingLeft) * 2;
    const room = parseFloat(cs.maxHeight) - pad, main = this.levels[0].el;
    // نقيس القائمة الرئيسية وحدها حتى لا يتغير حجمها كلما فُتحت قائمة فرعية
    this.scale = Math.max(0.62, Math.min(1, room / main.offsetHeight, this.width / main.offsetWidth));
    for (let l = 1; l < this.levels.length; l++) this.place(l);
    const bottom = Math.max(...this.levels.map((l) => l.el.offsetTop + l.el.offsetHeight));
    this.inner.style.transform = `scale(${this.scale})`;
    this.inner.style.height = bottom * this.scale + "px";
  }
  focus(row) {
    this.inner.querySelectorAll('.it[tabindex="0"]').forEach((r) => (r.tabIndex = -1));
    row.tabIndex = 0; row.focus();
  }
  key(e) {
    const level = this.levels.findIndex((l) => l.rows.includes(e.target));
    if (level < 0) return;
    const { rows, from } = this.levels[level], i = rows.indexOf(e.target), n = rows.length;
    const [into, out] = this.rtl ? ["ArrowLeft", "ArrowRight"] : ["ArrowRight", "ArrowLeft"];
    const go = { ArrowDown: (i + 1) % n, ArrowUp: (i - 1 + n) % n, Home: 0, End: n - 1 }[e.key];
    if (go !== undefined) { this.close(level + 1); this.focus(rows[go]); }
    else if ([into, "Enter", " "].includes(e.key)) {
      if (e.target.entry.children) { this.open(level, i); const r = this.levels[level + 1].rows[0]; if (r) this.focus(r); }
    } else if ((e.key === out || e.key === "Escape") && level > 0) {
      this.focus(this.levels[level - 1].rows[from]); this.close(level);
    } else return;
    e.preventDefault();
  }
}
