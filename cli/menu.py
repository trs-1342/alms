"""
cli/menu.py — İnteraktif menü sistemi
"""
import logging
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone

log = logging.getLogger(__name__)

# ─── Terminal yetenek tespiti (utils/term.py) ─────────────────
from utils.term import USE_COLOR as _USE_COLOR, USE_EMOJI as _USE_EMOJI, ic

def _c(code, text):
    return f"\033[{code}m{text}\033[0m" if _USE_COLOR else text

def cyan(t):    return _c("96", t)
def green(t):   return _c("92", t)
def yellow(t):  return _c("93", t)
def red(t):     return _c("91", t)
def bold(t):    return _c("1",  t)
def dim(t):     return _c("2",  t)
def blue(t):    return _c("94", t)

# ─── Dil ──────────────────────────────────────────────────────
TR = {
    "main_title":    "ALMS İndirici",
    "opt_list":      "Dersleri Listele",
    "opt_download":  "Dosya İndir",
    "opt_sync":      "Yeni Dosyaları Senkronize Et",
    "opt_today":     "Bugünkü Program / Takvim",
    "opt_open":      "İndirme Klasörünü Aç",
    "opt_settings":  "Ayarlar",
    "opt_status":    "Durum",
    "opt_auto":      "Otomatik Çalıştırma",
    "opt_exit":      "Çıkış",
    "opt_sinav":     "Sınav Takvimi",
    "opt_transkript": "Transkript & Not Ortalaması",
    "opt_program":   "Ders Programı",
    "opt_duyurular": "Duyurular (OBİS + LMS)",
    "opt_konular":   "Sınav Konuları",
    "opt_takvim":    "Zaman Çizelgesi",
    "opt_stats":     "İstatistikler",
    "opt_log":       "Aktivite Logu",
    "opt_export":    "Dışa Aktar",
    "choose":        "Seçiminiz",
    "back":          "Geri",
    "invalid":       "Geçersiz seçim.",
    "press_enter":   "Devam için Enter...",
    "all_types":     "Tümü",
    "pdf_only":      "PDF / Dökümanlar",
    "video_only":    "Videolar",
    "filter_course": "Ders filtresi (boş = hepsi)",
    "filter_week":   "Hafta no (boş = hepsi)",
    "no_files":      "Dosya bulunamadı.",
    "no_selection":  "Hiçbir dosya seçilmedi.",
    "select_hint":   "↑↓ hareket   SPACE seç   A hepsi   N hiçbiri   ENTER onayla   Q iptal",
    "selected":      "seçili",
    "settings_title":"Ayarlar",
    "set_dir":       "İndirme Klasörü",
    "set_parallel":  "Paralel İndirme",
    "set_lang":      "Dil",
    "current":       "Mevcut",
    "auto_title":    "Otomatik Çalıştırma",
    "auto_on":       "Etkinleştir",
    "auto_off":      "Devre Dışı Bırak",
    "auto_status":   "Durum",
    "auto_hour":     "Saat (0-23)",
    "auto_min":      "Dakika (0-59)",
    "no_schedule":   "Kapalı",
    "status_title":  "Sistem Durumu",
    "dup_removed":   "duplicate kaldırıldı",
    # Grup menüsü
    "opt_files":     "📂  Dosyalar" if _USE_EMOJI else "[D] Dosyalar",
    "opt_academic":  "🎓  Akademik" if _USE_EMOJI else "[A] Akademik",
    "opt_reports":   "📊  Durum & Raporlar" if _USE_EMOJI else "[R] Durum & Raporlar",
    "opt_notlar":    "Notlar",
    "opt_devamsizlik": "Devamsızlık",
    "opt_takvim_lms": "Zaman Çizelgesi (LMS)",
    "opt_notify_auto":    "Bildirim Otomasyonu",
    "notify_title":       "Bildirim Otomasyonu",
    "notify_enable":      "Etkinleştir",
    "notify_disable":     "Devre Dışı Bırak",
    "notify_interval":    "Kontrol aralığı (saat, örn: 1)",
    "notify_reset":       "Görülen Öğeleri Sıfırla",
    "notify_status_on":   "Etkin",
    "notify_status_off":  "Kapalı",
    "notify_every":       "Her",
    "notify_reset_done":  "Görülen öğeler sıfırlandı.",
    "notify_disabled":    "Devre dışı.",
    "notify_error":       "Hata.",
    "opt_cache":          "Çevrimdışı Önbellek",
    "cache_title":        "Çevrimdışı Önbellek",
    "cache_update":       "Tüm Verileri Güncelle (İnternete Bağlı)",
    "cache_clear":        "Önbelleği Temizle",
    "cache_browse":       "Önbelleği Görüntüle",
    "cache_fresh":        "taze",
    "cache_stale":        "eski",
    "cache_empty":        "yok",
    "cache_updated":      "Önbellek güncellendi",
    "cache_cleared":      "Önbellek temizlendi",
    "cache_offline_hint": "İnternet bağlantısı yok — önbellekten gösteriliyor",
    "cache_no_data":      "Bu veri önbellekte yok. Bağlantı kurarak önbelleği güncelleyin.",
    "cache_status_title": "Önbellek Durumu",
    "cache_ago":          "önce",
    "cache_session_needed": "OBİS oturumu gerekiyor...",
    "cache_connecting":   "OBİS bağlanıyor...",
    "cache_session_failed": "OBİS oturumu kurulamadı.",
    "cache_fetching":     "Veriler çekiliyor...",
    "cache_done":         "güncellendi",
    "cache_clear_confirm": "Tüm önbelleği temizle?",
    "cache_files_deleted": "dosya silindi",
    "cache_col_data":     "Veri",
    "cache_col_status":   "Durum",
    "cache_col_updated":  "Güncelleme",
    "cache_hint_update":  "→ tüm verileri güncelle",
    "cache_hint_clear":   "→ önbelleği temizle",
    "cache_saved":        "önbelleğe kaydedildi",
}

EN = {
    "main_title":    "ALMS Downloader",
    "opt_list":      "List Courses",
    "opt_download":  "Download Files",
    "opt_sync":      "Sync New Files",
    "opt_today":     "Today's Schedule / Calendar",
    "opt_open":      "Open Download Folder",
    "opt_settings":  "Settings",
    "opt_status":    "Status",
    "opt_auto":      "Auto Run",
    "opt_exit":      "Exit",
    "opt_sinav":     "Exam Schedule",
    "opt_transkript": "Transcript & GPA",
    "opt_program":   "Course Schedule",
    "opt_duyurular": "Announcements",
    "opt_konular":   "Exam Topics",
    "opt_takvim":    "Timeline",
    "opt_stats":     "Statistics",
    "opt_log":       "Activity Log",
    "opt_export":    "Export",
    "choose":        "Your choice",
    "back":          "Back",
    "invalid":       "Invalid choice.",
    "press_enter":   "Press Enter to continue...",
    "all_types":     "All",
    "pdf_only":      "PDF / Documents",
    "video_only":    "Videos",
    "filter_course": "Course filter (empty = all)",
    "filter_week":   "Week number (empty = all)",
    "no_files":      "No files found.",
    "no_selection":  "No files selected.",
    "select_hint":   "↑↓ move   SPACE toggle   A all   N none   ENTER confirm   Q cancel",
    "selected":      "selected",
    "settings_title":"Settings",
    "set_dir":       "Download Directory",
    "set_parallel":  "Parallel Downloads",
    "set_lang":      "Language",
    "current":       "Current",
    "auto_title":    "Auto Run",
    "auto_on":       "Enable",
    "auto_off":      "Disable",
    "auto_status":   "Status",
    "auto_hour":     "Hour (0-23)",
    "auto_min":      "Minute (0-59)",
    "no_schedule":   "Disabled",
    "status_title":  "System Status",
    "dup_removed":   "duplicates removed",
    # Group menu
    "opt_files":     "📂  Files"          if _USE_EMOJI else "[D] Files",
    "opt_academic":  "🎓  Academic"       if _USE_EMOJI else "[A] Academic",
    "opt_reports":   "📊  Status & Reports" if _USE_EMOJI else "[R] Status & Reports",
    "opt_notlar":    "Grades",
    "opt_devamsizlik": "Attendance",
    "opt_takvim_lms": "LMS Timeline",
    "opt_notify_auto":    "Notification Automation",
    "notify_title":       "Notification Automation",
    "notify_enable":      "Enable",
    "notify_disable":     "Disable",
    "notify_interval":    "Check interval (hours, e.g. 1)",
    "notify_reset":       "Reset Seen Items",
    "notify_status_on":   "Active",
    "notify_status_off":  "Off",
    "notify_every":       "Every",
    "notify_reset_done":  "Seen items have been reset.",
    "notify_disabled":    "Disabled.",
    "notify_error":       "Error.",
    "opt_cache":          "Offline Cache",
    "cache_title":        "Offline Cache",
    "cache_update":       "Update All Data (Requires Internet)",
    "cache_clear":        "Clear Cache",
    "cache_browse":       "Browse Cache",
    "cache_fresh":        "fresh",
    "cache_stale":        "stale",
    "cache_empty":        "none",
    "cache_updated":      "Cache updated",
    "cache_cleared":      "Cache cleared",
    "cache_offline_hint": "No internet connection — showing cached data",
    "cache_no_data":      "No cached data. Connect to internet and update the cache.",
    "cache_status_title": "Cache Status",
    "cache_ago":          "ago",
    "cache_session_needed": "OBIS session required...",
    "cache_connecting":   "Connecting to OBIS...",
    "cache_session_failed": "Could not establish OBIS session.",
    "cache_fetching":     "Fetching data...",
    "cache_done":         "updated",
    "cache_clear_confirm": "Clear all cached data?",
    "cache_files_deleted": "files deleted",
    "cache_col_data":     "Data",
    "cache_col_status":   "Status",
    "cache_col_updated":  "Updated",
    "cache_hint_update":  "→ fetch and cache all data",
    "cache_hint_clear":   "→ clear the cache",
    "cache_saved":        "saved to cache",
}


def _t(key):
    from core.config import get
    lang = get("language") or "tr"
    return (TR if lang == "tr" else EN).get(key, key)


import unicodedata
import re as _re
import random


def _visual_len(s: str) -> int:
    """Terminal görsel genişliği: ANSI kodları yok sayılır, emoji/CJK = 2 sütun."""
    plain = _re.sub(r'\033\[[^m]*m', '', s)
    total = 0
    for ch in plain:
        ea = unicodedata.east_asian_width(ch)
        total += 2 if ea in ('W', 'F') else 1
    return total


def _pad(text: str, width: int) -> str:
    """Metni `width` görsel sütuna kadar boşlukla doldur (geniş karakter farkını telafi eder)."""
    diff = width - _visual_len(text)
    return text + ' ' * max(0, diff)


_QUOTES = [
    "Kod yazmak zor değil; zor olan ne yazacağını bilmektir.",
    "Hata yapmak seni kötü yapmaz, aynı hatayı anlamadan tekrar etmek yapar.",
    "Stack Overflow seni kurtarabilir ama seni geliştirmez.",
    "Kopyaladığın kod çalışıyorsa şanslısın; anlıyorsan tehlikelisin.",
    "Bir dili öğrenmek başarı değildir, problemi çözebilmek başarıdır.",
    '"Biliyorum" dediğin anda gelişimin durur.',
    "En iyi yazılımcılar hızlı olanlar değil, hata ayıklamayı bilenlerdir.",
    "Proje bitirmek, tutorial izlemekten daha değerlidir.",
    "Temeli atlamanın bedelini her projede tekrar ödersin.",
    "Kodun çalışması yeterli değil; okunabilir olması seni profesyonel yapar.",
    "Disiplin, motivasyondan daha uzun yaşar.",
    "Her yeni teknolojiye atlamak seni ileri götürmez, derinleşmek götürür.",
    "Yazılım öğrenmek maraton; sprint gibi koşarsan yarı yolda kalırsın.",
    "her kod kusurludur, çünkü insanın kendisi böyledir.\n-trs"
]

_last_quote = [None]


def _random_quote() -> str:
    available = [q for q in _QUOTES if q != _last_quote[0]]
    q = random.choice(available)
    _last_quote[0] = q
    return q


def clear():
    os.system("cls" if platform.system() == "Windows" else "clear")


def header(title="", show_quote=False):
    clear()
    w = 54  # görsel genişlik: ╔ ile ╗ arasındaki sütun sayısı
    print(cyan("╔" + "═" * w + "╗"))
    print(cyan("║") + bold(_pad(f"  {_t('main_title')}", w)) + cyan("║"))
    if title:
        print(cyan("║") + yellow(_pad(f"  {title}", w)) + cyan("║"))
    print(cyan("╚" + "═" * w + "╝"))

    if show_quote:
        q = _random_quote()
        words  = q.split()
        lines  = []
        line   = ""
        for w_word in words:
            if len(line) + len(w_word) + 1 <= 50:
                line = (line + " " + w_word).strip()
            else:
                lines.append(line)
                line = w_word
        if line:
            lines.append(line)

        print()
        for l in lines:
            print(f"  {dim(l)}")

    print()


def menu(options, prompt=""):
    for i, opt in enumerate(options, 1):
        print(f"  {cyan(f'[{i}]')} {opt}")
    print()
    while True:
        try:
            raw = input(f"  {bold(prompt or _t('choose'))}: ").strip()
            if not raw:
                return -1
            n = int(raw)
            if 1 <= n <= len(options):
                return n - 1
            print(f"  {red(_t('invalid'))}")
        except (ValueError, KeyboardInterrupt):
            return -1


def ask(prompt, default=""):
    hint = f" {dim('['+default+']')}" if default else ""
    try:
        v = input(f"  {prompt}{hint}: ").strip()
        return v if v else default
    except KeyboardInterrupt:
        return default


def yn(prompt, default=True):
    hint = (green("E") + "/" + dim("H")) if default else (dim("E") + "/" + green("H"))
    try:
        r = input(f"  {prompt} [{hint}]: ").strip().lower()
        return default if not r else r in ("e", "y", "evet", "yes", "1")
    except KeyboardInterrupt:
        return default


def pause():
    if not sys.stdin.isatty():
        return  # non-TTY ortamda (pipe, script, test) sessizce geç
    try:
        input(f"\n  {dim(_t('press_enter'))}")
    except (KeyboardInterrupt, EOFError):
        pass


# ─── Ok tuşu + Space seçici ───────────────────────────────────
def _getch():
    if platform.system() == "Windows":
        import msvcrt
        ch = msvcrt.getch()
        if ch in (b"\xe0", b"\x00"):
            ch2 = msvcrt.getch()
            return "UP" if ch2 == b"H" else "DOWN" if ch2 == b"P" else None
        return ch.decode(errors="replace")
    else:
        import tty, termios
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            ch = sys.stdin.read(1)
            if ch == "\x1b":
                c2 = sys.stdin.read(1)
                if c2 == "[":
                    c3 = sys.stdin.read(1)
                    return "UP" if c3 == "A" else "DOWN" if c3 == "B" else None
            return ch
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old)


def _group_by_course(files):
    groups = {}
    for f in files:
        key = f["course_code"] or f["course_name"][:12]
        groups.setdefault(key, []).append(f)
    return groups


def file_selector(files):
    if not files:
        return []

    from core.downloader import is_downloaded

    groups      = _group_by_course(files)
    selected    = {id(f): False for f in files}
    downloaded  = {id(f): is_downloaded(f) for f in files}
    all_ordered = [f for gfiles in groups.values() for f in gfiles]
    filt        = ""
    cursor      = 0
    PAGE        = 15
    filter_mode = False

    def _filtered():
        if not filt:
            return all_ordered
        kw = filt.lower()
        return [
            f for f in all_ordered
            if kw in f["file_name"].lower()
            or kw in f["course_code"].lower()
        ]

    def _render(ordered):
        clear()
        print(cyan("╔" + "═" * 54 + "╗"))
        title = f"Dosya Seç  {yellow('/ ' + filt) if filt else ''}"
        print(cyan("║") + bold(f"  {title:<52}") + cyan("║"))
        print(cyan("╚" + "═" * 54 + "╝"))

        hint_items = [
            ("↑↓", "hareket"), ("SPACE", "seç"), ("G", "grup"),
            ("A", "hepsi"), ("N", "temizle"),
            ("F", "filtrele  ESC=temizle  ENTER=kapat"),
            ("ENTER", "onayla"), ("Q", "iptal"),
        ]
        hint = "  ".join(f"{bold(k)} {dim(v)}" for k, v in hint_items)
        print(f"  {hint}")

        if filter_mode:
            print(f"\n  {yellow('Filtre:')} {filt}{cyan('█')}")
        print()

        if not ordered:
            print(f"  {dim('Eşleşen dosya yok.')}")
        else:
            start = max(0, cursor - PAGE // 2)
            end   = min(len(ordered), start + PAGE)
            if end - start < PAGE:
                start = max(0, end - PAGE)

            prev_code = None
            for i in range(start, end):
                f    = ordered[i]
                code = f["course_code"] or f["course_name"][:12]

                if code != prev_code:
                    g_all = groups.get(code, [])
                    g_sel = sum(1 for gf in g_all if selected[id(gf)])
                    arrow_h = cyan("▶") if i == cursor else " "
                    print(f"\n  {arrow_h} {bold(cyan(code))}  {dim(f'{g_sel}/{len(g_all)}')}")
                    prev_code = code

                mb      = f"{f['size_bytes']/1_048_576:.1f} MB"
                is_dl   = downloaded.get(id(f), False)
                is_sel  = selected[id(f)]
                is_cur  = i == cursor

                if is_sel:
                    chk = green("●")
                elif is_dl:
                    chk = yellow("◉")
                else:
                    chk = dim("○")

                dl_tag = dim(" ✓") if is_dl else "  "
                name = f["file_name"][:38]
                row  = f"  {chk} W{f['week']:02d}  {name:<38}{dl_tag} {mb:>7}"
                arrow = bold(cyan("  ▶ ")) if is_cur else "    "

                if is_cur:
                    line = bold(row)
                elif is_sel:
                    line = green(row)
                elif is_dl:
                    line = yellow(row)
                else:
                    line = row

                print(f"{arrow}{line}")

        total_sel  = sum(1 for v in selected.values() if v)
        total_dl   = sum(1 for v in downloaded.values() if v)
        sel_mb     = sum(f["size_bytes"] for f in all_ordered if selected[id(f)]) / 1_048_576
        sel_label  = _t("selected")
        count_str  = f"{len(_filtered())}/{len(all_ordered)}" if filt else str(len(all_ordered))
        dl_str     = f"  {yellow(f'◉ {total_dl} indirilmiş')}" if total_dl else ""
        print(f"\n  {yellow(f'{total_sel} {sel_label}  (~{sel_mb:.1f} MB)')}  {dim(count_str + ' dosya')}{dl_str}")

    def _toggle_group(f, ordered):
        code   = f["course_code"] or f["course_name"][:12]
        gfiles = groups.get(code, [])
        visible = [gf for gf in gfiles if gf in ordered]
        all_on  = all(selected[id(gf)] for gf in visible)
        for gf in visible:
            selected[id(gf)] = not all_on

    while True:
        ordered = _filtered()
        safe_cursor = min(cursor, max(0, len(ordered) - 1))
        if safe_cursor != cursor:
            cursor = safe_cursor

        _render(ordered)
        key = _getch()

        if filter_mode:
            if key in ("\r", "\n"):
                filter_mode = False
            elif key in ("\x1b",):
                filter_mode = False
                filt = ""
                cursor = 0
            elif key in ("f", "F"):
                filter_mode = False
            elif key == "UP":
                filter_mode = False
                cursor = (cursor - 1) % max(1, len(ordered))
            elif key == "DOWN":
                filter_mode = False
                cursor = (cursor + 1) % max(1, len(ordered))
            elif key in ("\x7f", "\x08"):
                filt = filt[:-1]
                cursor = 0
            elif key == "\x03":
                return []
            elif key and len(key) == 1 and key.isprintable():
                filt += key
                cursor = 0
            continue

        if not ordered:
            if key in ("q", "Q", "\x03", "\x1b"):
                return []
            elif key in ("f", "F"):
                filter_mode = True
                filt = ""
            continue

        if key == "UP":
            cursor = (cursor - 1) % len(ordered)
        elif key == "DOWN":
            cursor = (cursor + 1) % len(ordered)
        elif key == " ":
            f = ordered[cursor]
            selected[id(f)] = not selected[id(f)]
        elif key in ("g", "G"):
            _toggle_group(ordered[cursor], ordered)
        elif key in ("a", "A"):
            for f in ordered:
                selected[id(f)] = True
        elif key in ("n", "N"):
            for f in ordered:
                selected[id(f)] = False
        elif key in ("f", "F"):
            filter_mode = True
            cursor = 0
        elif key in ("\r", "\n"):
            return [f for f in all_ordered if selected[id(f)]]
        elif key in ("q", "Q", "\x03", "\x1b"):
            return []


# ─── Ders listesi ─────────────────────────────────────────────
def screen_list_courses(token):
    from core.api import get_active_courses
    from utils.spinner import Spinner
    header(_t("opt_list"))
    with Spinner("Dersler alınıyor..."):
        courses = get_active_courses(token)

    print(f"\n  {bold('Kod'):<12} {bold('Ders'):<44} {bold('İlerleme')}")
    print("  " + cyan("─" * 68))
    for c in courses:
        code = yellow(c.get("courseCode", "?"))
        name = c.get("name", "").strip()[:42]
        prog = c.get("progress", 0)
        filled = int(prog / 10)
        bar = green("█" * filled) + dim("░" * (10 - filled))
        print(f"  {code:<20} {name:<44} {bar} {prog}%")

    print()
    print(f"  {dim('Ders kodunu indirme filtresinde kullanabilirsin.')}")
    print()
    pause()


# ─── Sınav Takvimi ────────────────────────────────────────────
def screen_sinav():
    """OBİS sınav takvimini menüden göster."""
    header(_t("opt_sinav"))

    try:
        from core.obis import get_session, get_sinav_tarihleri, print_sinav_tarihleri
    except ImportError:
        print(f"  {red('OBİS modülü bulunamadı.')}")
        pause()
        return

    from utils.spinner import Spinner
    with Spinner("OBİS bağlanıyor..."):
        session = get_session()

    if not session:
        from core import cache as _cache
        cached, updated_at = _cache.load("sinav")
        if cached:
            print(f"\n  {yellow('⚠')}  {_t('cache_offline_hint')}")
            if updated_at:
                print(f"  {dim(updated_at[:16].replace('T', ' '))}")
            print()
            print_sinav_tarihleri(cached)
        else:
            print(f"\n  {dim(_t('cache_no_data'))}")
        pause()
        return

    with Spinner("Sınav tarihleri alınıyor..."):
        sinavlar = get_sinav_tarihleri(session)

    if sinavlar:
        from core import cache as _cache
        _cache.save("sinav", sinavlar)

    print_sinav_tarihleri(sinavlar)
    pause()


# ─── İndirme ──────────────────────────────────────────────────
def screen_download(token):
    from core.api import get_active_courses
    from core.downloader import collect_files, download_all, deduplicate, sync_manifest_with_disk
    from utils.logger import log_action
    from utils.spinner import Spinner

    header(_t("opt_download"))
    sync_manifest_with_disk()

    with Spinner("Dersler alınıyor..."):
        courses = get_active_courses(token)

    if not courses:
        print(f"  {red('Ders bulunamadı.')}")
        pause()
        return

    print(f"  {bold('Hangi dersleri tarayalım?')}")
    print(f"  {dim('(Boş bırak = hepsi)')}\n")
    for i, c in enumerate(courses, 1):
        code = c.get("courseCode", "?")
        name = c.get("name", "").strip()[:38]
        print(f"  {cyan(f'[{i}]')} {yellow(code):<10} {name}")
    print(f"  {cyan('[0]')} Tümü\n")

    raw = ask("Ders numaraları (örn: 1,3 — boş = hepsi)", "")
    selected_courses = []
    if raw:
        for part in raw.split(","):
            part = part.strip()
            if part.isdigit() and part != "0":
                idx = int(part) - 1
                if 0 <= idx < len(courses):
                    selected_courses.append(courses[idx])
    if not selected_courses:
        selected_courses = courses

    if len(selected_courses) == 1:
        c = selected_courses[0]
        code = c.get("courseCode", c.get("name", "")[:10])
        print(f"\n  {bold(code)} için dosya tipi:")
        ft_idx = menu([_t("all_types"), _t("pdf_only"), _t("video_only")])
        course_filters = {id(c): {0: None, 1: "pdf", 2: "video"}.get(ft_idx)}
        global_ft = course_filters[id(c)]
    else:
        print(f"\n  {bold('Dosya tipi')} ({len(selected_courses)} ders için):")
        ft_idx = menu([
            _t("all_types"),
            _t("pdf_only"),
            _t("video_only"),
            "Her ders için ayrı ayrı sor",
        ])
        ft_map = {0: None, 1: "pdf", 2: "video"}
        if ft_idx == 3:
            course_filters = {}
            for c in selected_courses:
                code = c.get("courseCode", c.get("name", "")[:10])
                print(f"\n  {yellow(code)} için dosya tipi:")
                ci = menu([_t("all_types"), _t("pdf_only"), _t("video_only")])
                course_filters[id(c)] = ft_map.get(ci)
            global_ft = None
        else:
            global_ft = ft_map.get(ft_idx)
            course_filters = {id(c): global_ft for c in selected_courses}

    week_raw = ask(_t("filter_week"))
    week_f   = int(week_raw) if week_raw.isdigit() else None

    with Spinner("Dosyalar taranıyor..."):
        all_files = []
        for c in selected_courses:
            ft = course_filters.get(id(c), global_ft)
            chunk = collect_files(
                token, [c],
                file_type=ft,
                course_filter=None,
                week_filter=week_f,
                dedup=True,
            )
            all_files.extend(chunk)

    if not all_files:
        print(f"\n  {red(_t('no_files'))}")
        pause()
        return

    total_mb = sum(f["size_bytes"] for f in all_files) / 1_048_576
    print(f"\n  {green(str(len(all_files)))} dosya  (~{total_mb:.0f} MB)")
    pause()

    chosen = file_selector(all_files)

    if not chosen:
        clear()
        print(f"\n  {yellow(_t('no_selection'))}")
        pause()
        return

    from core.downloader import is_downloaded
    already = [f for f in chosen if is_downloaded(f)]
    force   = False
    if already:
        clear()
        print(f"\n  {yellow(f'⚠️  {len(already)} dosya zaten indirilmiş:')}")
        for f in already[:5]:
            print(f"  {dim('•')} {f['course_code']} W{f['week']:02d}  {f['file_name'][:45]}")
        if len(already) > 5:
            print(f"  {dim(f'... ve {len(already)-5} dosya daha')}")
        print()
        force = yn("Zaten indirilen dosyaları tekrar indir?", default=False)
        print()

    from core.config import get_download_dir
    dl_dir = get_download_dir()
    print(f"\n  {bold('📁')} {dl_dir}\n")

    completed = []

    def on_progress(done, total, f, result):
        status = (green("✅") if result["ok"] and not result.get("skipped")
                  else dim("⬛") if result.get("skipped") else red("❌"))
        b = 22
        filled = int(b * done / max(total, 1))
        bar = green("█" * filled) + dim("░" * (b - filled))
        print(f"\r  [{bar}] {done}/{total} {status} {f['file_name'][:32]:<32}",
              end="", flush=True)
        if result["ok"] and not result.get("skipped"):
            completed.append((f, result.get("path", "")))

    log_action("download_start", {"selected": len(chosen)})
    result = download_all(token, chosen, only_new=not force, on_progress=on_progress)
    log_action("download_end", {
        "ok": result["ok"], "skipped": result["skipped"], "failed": result["failed"],
    })
    print()

    if result["ok"] > 0:
        from utils.notify import send as notify
        from core.config import get as cfg_get
        if cfg_get("notify_desktop"):
            notify(
                "ALMS İndirici",
                f"{result['ok']} dosya indirildi"
                + (f", {result['failed']} başarısız" if result["failed"] else ""),
            )
    print(f"\n  {green('✅')} {result['ok']} indirildi  "
          f"{dim('⬛')} {result['skipped']} atlandı  "
          f"{red('❌')} {result['failed']} başarısız")

    if completed:
        print(f"\n  {bold('İndirilenler:')}")
        for f, path in completed:
            week_label = f"Hafta {f['week']:02d}"
            print(f"  {dim('📄')} {cyan(f['course_code']):<10} {dim(week_label)}  "
                  f"{f['file_name']}")
            print(f"      {dim(path)}")

    if result["failed_files"]:
        print(f"\n  {red('Başarısız:')}")
        for ff in result["failed_files"]:
            print(f"    {dim('•')} {ff['file']} — {red(ff['error'][:60])}")

    if result["ok"] > 0:
        from core.config import get as cfg_get
        if cfg_get("open_after_download"):
            cmd_open()
        elif yn("\n  İndirme klasörünü aç?", default=False):
            cmd_open()

    pause()


# ─── Bugün ────────────────────────────────────────────────────
def screen_today(token):
    from core.api import get_calendar
    header(_t("opt_today"))

    acts = get_calendar(token, days=14)
    now  = datetime.now(timezone.utc).date()

    today     = [a for a in acts if (a.get("dueDate") or "")[:10] == str(now)]
    upcoming  = [a for a in acts if (a.get("dueDate") or "")[:10] > str(now)]

    if today:
        print(f"  {bold(yellow('Bugün'))} {dim('— ' + str(now))}\n")
        for a in today:
            atype = a.get("activityType", "")
            color = red if atype == "Exam" else yellow if atype == "Assignment" else str
            print(f"  {color('●')} {a.get('courseName','')[:28]:<28} {color(a.get('activityName','')[:36])}")
        print()

    if upcoming:
        print(f"  {bold('Yaklaşan')}\n")
        print(f"  {dim('Tarih'):<14} {dim('Ders'):<28} {dim('Aktivite'):<36} {dim('Tür')}")
        print("  " + dim("─" * 85))
        for a in upcoming[:10]:
            due    = cyan((a.get("dueDate") or "")[:10])
            course = a.get("courseName", "")[:26]
            name   = a.get("activityName", "")[:34]
            atype  = a.get("activityType", "")
            color  = red if atype == "Exam" else yellow if atype == "Assignment" else str
            print(f"  {due:<22} {course:<28} {color(name):<43} {dim(atype)}")
    elif not today:
        print(f"  {dim('Yaklaşan aktivite yok.')}")

    pause()


# ─── Klasörü aç ───────────────────────────────────────────────
def cmd_open():
    from core.config import get_download_dir
    dl = get_download_dir()
    dl.mkdir(parents=True, exist_ok=True)
    system = platform.system()
    if system == "Windows":
        os.startfile(str(dl))
    elif system == "Darwin":
        subprocess.run(["open", str(dl)])
    else:
        for cmd in ["xdg-open", "nautilus", "thunar", "dolphin", "nemo"]:
            try:
                subprocess.Popen([cmd, str(dl)],
                                  stdout=subprocess.DEVNULL,
                                  stderr=subprocess.DEVNULL)
                break
            except FileNotFoundError:
                continue
    print(f"\n  📁 {dl}")


# ─── Durum ────────────────────────────────────────────────────
def screen_status(token, username):
    from core.auth import get_active_session
    from core.config import get_download_dir
    from utils.scheduler import get_schedule_status
    from utils.network import check_alms_reachable
    from utils.paths import CONFIG_DIR, MANIFEST_FILE
    import json

    header(_t("status_title"))
    now = datetime.now(timezone.utc)

    # ── Sürüm + güncelleme ────────────────────────────────────
    try:
        from utils.version import get_current_version, get_version_info
        ver  = get_current_version()
        info = get_version_info()
        build = info.get("build", "")
        build_str = dim(f" ({build})") if build else ""
        ver_str = cyan(f"v{ver}") + build_str
    except Exception:
        ver_str = dim("bilinmiyor")

    # Güncelleme bilgisi: modül-level _update_result kullan (circular import yok)
    try:
        import sys as _sys
        _menu_mod = _sys.modules.get(__name__, None)
        _ur = getattr(_menu_mod, "_update_result", None) if _menu_mod else None
        if _ur and _ur[0]:
            _, count, remote_ver = _ur
            rv = f" → v{remote_ver}" if remote_ver else ""
            upd_str = yellow(f"{ic('⬆️','[^]')}  {count} güncelleme mevcut{rv}  →  alms update")
        else:
            upd_str = green("Güncel")
    except Exception:
        upd_str = dim("kontrol edilmedi")

    print(f"  {ic('🏷️','[v]')}   {bold('Sürüm')}      : {ver_str}  {upd_str}")

    # ── ALMS Token ────────────────────────────────────────────
    active = get_active_session()
    if active:
        exp  = datetime.fromisoformat(active["expires"])
        if exp.tzinfo is None:
            exp = exp.replace(tzinfo=timezone.utc)
        mins = int((exp - now).total_seconds() / 60)
        token_str = (
            green(f"Geçerli ({mins} dk kaldı)") if mins > 30
            else yellow(f"{ic('⚠️','[!]')}  Süresi dolmak üzere ({mins} dk kaldı)")
            if mins > 0 else red("Süresi dolmuş")
        )
        print(f"  {ic('👤','[@]')}  {bold('Kullanıcı')}  : {green(username)}")
        print(f"  {ic('🔑','[k]')}  {bold('Token')}     : {token_str}")
    else:
        print(f"  {ic('🔑','[k]')}  {bold('Token')}     : {red('Süresi dolmuş')}")

    dl = get_download_dir()
    print(f"  {ic('📁','[f]')}  {bold('İndirme')}    : {dl}")

    if MANIFEST_FILE.exists():
        try:
            mf = json.loads(MANIFEST_FILE.read_text())
            print(f"  {ic('📦','[p]')}  {bold('İndirilen')}  : {cyan(str(len(mf)) + ' dosya')}")
        except Exception:
            pass

    sched = get_schedule_status()
    print(f"  {ic('🕐','[t]')}  {bold('Otomasyon')}  : {yellow(sched) if sched else dim(_t('no_schedule'))}")

    reachable, msg = check_alms_reachable()
    net_str = green("Erişilebilir") if reachable else red(f"Erişilemiyor — {msg}")
    print(f"  {ic('🌐','[n]')}  {bold('ALMS Ağ')}    : {net_str}")

    # ── OBİS oturum durumu ────────────────────────────────────
    try:
        from core.obis import load_session, _test_session
        obis_cookie = load_session()
        if obis_cookie:
            obis_ok = _test_session(obis_cookie)
            obis_str = green("Geçerli") if obis_ok else yellow("Sona ermiş  →  alms obis --setup")
        else:
            obis_str = dim("Kurulmamış  →  alms obis --setup")
        print(f"  {ic('🎓','[o]')}  {bold('OBİS')}       : {obis_str}")
    except Exception:
        pass

    print(f"  {ic('💻','[s]')}  {bold('Platform')}   : {platform.system()} {platform.release()}")
    print(f"  {ic('📂','[c]')}  {bold('Config')}     : {dim(str(CONFIG_DIR))}")
    print()
    pause()


# ─── Transkript ───────────────────────────────────────────────
def screen_transkript():
    try:
        from core.obis import (get_session, get_transkript, print_transkript,
                               get_notlar, simulate_final_grades, print_final_simulation)
    except ImportError as e:
        header(_t("opt_transkript"))
        print(f"  ⚠  Modül yüklenemedi: {e}")
        pause(); return

    session = get_session()
    if not session:
        header(_t("opt_transkript"))
        from core import cache as _cache
        cached, updated_at = _cache.load("transkript")
        if cached:
            print(f"\n  {yellow('⚠')}  {_t('cache_offline_hint')}")
            if updated_at:
                print(f"  {dim(updated_at[:16].replace('T', ' '))}")
            print()
            print_transkript(cached)
        else:
            print(f"\n  {dim(_t('cache_no_data'))}")
        pause(); return

    while True:
        header(_t("opt_transkript"))
        idx = menu([
            "Transkript & Not Ortalaması",
            "Final Simülasyonu  (Finalden kaç alsam CC/BB alırım?)",
            _t("back"),
        ])

        if idx == 0:
            header(_t("opt_transkript"))
            with __import__("utils.spinner", fromlist=["Spinner"]).Spinner("Transkript yükleniyor..."):
                data = get_transkript(session)
            if data:
                from core import cache as _cache
                _cache.save("transkript", data)
            print_transkript(data)
            pause()

        elif idx == 1:
            header(_t("opt_transkript"))
            with __import__("utils.spinner", fromlist=["Spinner"]).Spinner("Notlar yükleniyor..."):
                notlar = get_notlar(session)
            print_final_simulation(simulate_final_grades(notlar))
            pause()

        else:
            return


# ─── Ders Programı ────────────────────────────────────────────
def screen_program():
    header(_t("opt_program"))
    try:
        from core.obis import get_session, get_ders_programi, print_ders_programi
    except ImportError as e:
        print(f"  ⚠  Modül yüklenemedi: {e}")
        pause(); return
    session = get_session()
    if not session:
        from core import cache as _cache
        cached, updated_at = _cache.load("program")
        if cached:
            print(f"\n  {yellow('⚠')}  {_t('cache_offline_hint')}")
            if updated_at:
                print(f"  {dim(updated_at[:16].replace('T', ' '))}")
            print()
            print_ders_programi(cached)
        else:
            print(f"\n  {dim(_t('cache_no_data'))}")
        pause(); return
    with __import__("utils.spinner", fromlist=["Spinner"]).Spinner("Ders programı yükleniyor..."):
        dersler = get_ders_programi(session)
    if dersler:
        from core import cache as _cache
        _cache.save("program", dersler)
    print_ders_programi(dersler)
    pause()


# ─── Sınav Konuları ───────────────────────────────────────────
def screen_konular(token: str, username: str):
    try:
        from core.topics import list_topics, print_topics, submit_topic, vote_topic
        from core.firebase import is_configured, setup_firebase
    except ImportError as e:
        header(_t("opt_konular"))
        print(f"  ⚠  Modül yüklenemedi: {e}")
        pause(); return

    if not is_configured():
        header(_t("opt_konular"))
        print(f"  ⚠️  Firebase bağlantısı kurulmamış.")
        print("  " + dim("Kurmak için: alms konular --setup"))
        choice = input("  Şimdi kur? [E/h]: ").strip().lower()
        if choice in ("", "e", "evet"):
            setup_firebase()
        pause(); return

    student_no = str(username) if username and str(username) not in ("", "?", "None") else ""

    opts_k = ["Konuları Listele", "Konu Ekle", "Oya Katıl", _t("back")]

    while True:
        header(_t("opt_konular"))
        idx = menu(opts_k)

        if idx == 0:
            # Listele
            header(_t("opt_konular"))
            with __import__("utils.spinner", fromlist=["Spinner"]).Spinner("Yükleniyor..."):
                topics = list_topics(limit=30)
            print_topics(topics)
            pause()

        elif idx == 1:
            # Konu Ekle
            if not student_no:
                header(_t("opt_konular"))
                print(f"  {red('❌')} Oturum bilgisi alınamadı — lütfen yeniden giriş yapın.")
                pause()
                continue
            header(_t("opt_konular"))
            submit_topic(student_no)
            pause()

        elif idx == 2:
            # Oya Katıl
            if not student_no:
                header(_t("opt_konular"))
                print(f"  {red('❌')} Oturum bilgisi alınamadı — lütfen yeniden giriş yapın.")
                pause()
                continue
            header(_t("opt_konular"))
            with __import__("utils.spinner", fromlist=["Spinner"]).Spinner("Konular yükleniyor..."):
                topics = list_topics(limit=30)
            if not topics:
                print(f"\n  {dim('Henüz oylanacak konu yok.')}")
                pause()
                continue
            print_topics(topics)
            try:
                topic_id = input("  Konu ID girin (ilk 8 karakter): ").strip()
            except (KeyboardInterrupt, EOFError):
                continue
            if topic_id:
                vote_topic(topic_id, student_no)
                pause()

        else:
            # Geri veya geçersiz
            return


# ─── Duyurular ────────────────────────────────────────────────
def screen_duyurular(token: str):
    header(_t("opt_duyurular"))
    try:
        from core.obis import get_session, get_obis_duyurular, get_lms_duyurular, print_duyurular
    except ImportError as e:
        print(f"  ⚠  Modül yüklenemedi: {e}")
        pause(); return
    session = get_session()
    obis_d, lms_d = [], []
    with __import__("utils.spinner", fromlist=["Spinner"]).Spinner("Duyurular yükleniyor..."):
        if session:
            obis_d = get_obis_duyurular(session)
        if token:
            lms_d = get_lms_duyurular(token)
    print_duyurular(obis_d, lms_d)
    pause()


# ─── Zaman Çizelgesi ──────────────────────────────────────────
def screen_takvim(token: str):
    # LMS web UI farklı auth sistemi kullandığından scraping çalışmıyor.
    # ALMS API üzerinden çalışan screen_today kullanılıyor.
    screen_today(token)


# ─── Ayarlar ──────────────────────────────────────────────────
def screen_settings():
    from core import config as cfg

    while True:
        header(_t("settings_title"))
        c        = cfg.load()
        open_aft = c.get("open_after_download", False)
        notify   = c.get("notify_desktop", True)

        # OBİS session durumu
        from utils.paths import CONFIG_DIR as _CONFIG_DIR
        _sess_file = _CONFIG_DIR / "obis_session"
        if _sess_file.exists():
            import time as _time
            _age_s = _time.time() - _sess_file.stat().st_mtime
            if _age_s < 3600:
                _age_str = f"{int(_age_s/60)} dk önce kaydedildi"
            elif _age_s < 86400:
                _age_str = f"{int(_age_s/3600)} saat önce kaydedildi"
            else:
                _age_str = f"{int(_age_s/86400)} gün önce kaydedildi"
            _obis_status = green("✅ Kayıtlı") + dim(f"  ({_age_str})")
        else:
            _obis_status = dim("❌ Yok  (alms obis --setup)")

        print(f"  {cyan('[1]')} {_t('set_dir'):<34} {dim(c.get('download_dir',''))}")
        print(f"  {cyan('[2]')} {_t('set_parallel'):<34} {yellow(str(c.get('parallel',3)))}")
        print(f"  {cyan('[3]')} {_t('set_lang'):<34} {yellow(c.get('language','tr'))}")
        print(f"  {cyan('[4]')} {'İndirince klasörü otomatik aç':<34} {green('Açık') if open_aft else dim('Kapalı')}")
        print(f"  {cyan('[5]')} {'Masaüstü bildirimi':<34} {green('Açık') if notify else dim('Kapalı')}")
        print(f"  {dim('─' * 52)}")
        print(f"  {'OBİS Oturumu':<34} {_obis_status}")
        print(f"  {cyan('[0]')} {_t('back')}")
        print()
        raw = input(f"  {bold(_t('choose'))}: ").strip()
        if raw == "1":
            new = ask(_t("set_dir"), c.get("download_dir", ""))
            if new:
                cfg.set_value("download_dir", new)
        elif raw == "2":
            new = ask(f"{_t('set_parallel')} (1-10)", str(c.get("parallel", 3)))
            if new.isdigit() and 1 <= int(new) <= 10:
                cfg.set_value("parallel", int(new))
        elif raw == "3":
            idx = menu(["Türkçe (tr)", "English (en)"])
            if idx == 0:
                cfg.set_value("language", "tr")
            elif idx == 1:
                cfg.set_value("language", "en")
        elif raw == "4":
            cfg.set_value("open_after_download", not open_aft)
        elif raw == "5":
            cfg.set_value("notify_desktop", not notify)
        else:
            break


# ─── Otomasyon ────────────────────────────────────────────────
def screen_auto(token=None):
    from utils.scheduler import add_schedule, remove_schedule, get_schedule_status
    from utils.paths import LOG_FILE
    from core import config as cfg

    header(_t("auto_title"))
    st = get_schedule_status()
    saved_courses = cfg.get("auto_sync_courses") or []

    print(f"  {bold(_t('auto_status'))}: {yellow(st) if st else dim(_t('no_schedule'))}")
    if saved_courses:
        print(f"  {bold('Seçili dersler')}: {cyan(', '.join(saved_courses))}")
    else:
        print(f"  {bold('Seçili dersler')}: {dim('Tümü')}")
    print()

    idx = menu([_t("auto_on"), "Ders Seçimini Güncelle", _t("auto_off"), _t("back")])

    if idx == 0:
        h = ask(_t("auto_hour"), "8")
        m = ask(_t("auto_min"),  "0")
        h = int(h) if h.isdigit() and 0 <= int(h) <= 23 else 8
        m = int(m) if m.isdigit() and 0 <= int(m) <= 59 else 0

        courses = _pick_auto_courses(token, saved_courses)
        cfg.set_value("auto_sync_courses", courses)
        cfg.set_value("auto_sync", True)
        cfg.set_value("auto_sync_hour", h)
        cfg.set_value("auto_sync_min", m)

        from utils.scheduler import _ensure_cron_running
        _ensure_cron_running()
        ok = add_schedule(h, m, str(LOG_FILE), courses or None)
        label = f"{h:02d}:{m:02d}"
        if courses:
            label += f" — {', '.join(courses)}"
        else:
            label += " — tüm dersler"
        print(f"\n  {green('✅ Etkinleştirildi: ' + label) if ok else red('❌ Hata.')}")

    elif idx == 1:
        courses = _pick_auto_courses(token, saved_courses)
        cfg.set_value("auto_sync_courses", courses)
        h = cfg.get("auto_sync_hour") or 8
        m = cfg.get("auto_sync_min")  or 0
        add_schedule(h, m, str(LOG_FILE), courses or None)
        label = ', '.join(courses) if courses else 'tüm dersler'
        print(f"\n  {green('✅ Ders seçimi güncellendi: ' + label)}")

    elif idx == 2:
        ok = remove_schedule()
        cfg.set_value("auto_sync", False)
        print(f"\n  {green('✅ Devre dışı.') if ok else red('❌ Hata.')}")

    pause()


def _pick_auto_courses(token, current: list[str]) -> list[str]:
    print()
    print(f"  {bold('Hangi dersler otomatik indirilsin?')}")
    print(f"  {dim('(Hiçbirini seçmezsen tüm dersler indirilir)')}\n")

    if token is None:
        raw = ask("Ders kodları (virgülle ayır, boş = hepsi)", ",".join(current))
        return [c.strip() for c in raw.split(",") if c.strip()] if raw else []

    try:
        from core.api import get_active_courses
        courses = get_active_courses(token)
    except Exception:
        raw = ask("Ders kodları (virgülle ayır, boş = hepsi)", ",".join(current))
        return [c.strip() for c in raw.split(",") if c.strip()] if raw else []

    if not courses:
        return []

    print(f"  {dim('Seçmek için numaraları virgülle gir. Boş bırak = hepsi.')}\n")
    for i, c in enumerate(courses, 1):
        code = c.get("courseCode", "?")
        name = c.get("name", "").strip()[:40]
        sel  = green("●") if code in current else dim("○")
        print(f"  {cyan(f'[{i}]')} {sel} {yellow(code):<10} {name}")

    print()
    raw = ask("Numara(lar) (örn: 1,3,5 — boş = hepsi)", "")
    if not raw:
        return []

    selected = []
    for part in raw.split(","):
        part = part.strip()
        if part.isdigit():
            idx = int(part) - 1
            if 0 <= idx < len(courses):
                code = courses[idx].get("courseCode", "")
                if code:
                    selected.append(code)
    return selected


# ─── İstatistikler ────────────────────────────────────────────
def screen_stats():
    from utils.paths import MANIFEST_FILE, CONFIG_DIR
    from core.config import get_download_dir
    import json

    header("İstatistikler")

    if not MANIFEST_FILE.exists():
        print(f"  {dim('Henüz hiç dosya indirilmedi.')}")
        pause()
        return

    try:
        mf = json.loads(MANIFEST_FILE.read_text())
    except Exception:
        print(f"  {red('Manifest okunamadı.')}")
        pause()
        return

    course_stats: dict[str, dict] = {}
    total_bytes = 0
    missing     = 0

    for path_str in mf.values():
        p = __import__("pathlib").Path(path_str)
        try:
            dl_root  = get_download_dir()
            rel      = p.relative_to(dl_root)
            course   = rel.parts[0] if len(rel.parts) > 0 else "?"
        except ValueError:
            course = "?"

        size = p.stat().st_size if p.exists() else 0
        if not p.exists():
            missing += 1

        if course not in course_stats:
            course_stats[course] = {"count": 0, "bytes": 0}
        course_stats[course]["count"] += 1
        course_stats[course]["bytes"] += size
        total_bytes += size

    total_mb = total_bytes / 1_048_576
    print(f"  {bold('Toplam dosya')}  : {cyan(str(len(mf)))}")
    print(f"  {bold('Toplam boyut')} : {cyan(f'{total_mb:.1f} MB')}")
    if missing:
        print(f"  {bold('Eksik (silindi)')}: {yellow(str(missing))}")
    print()

    print(f"  {bold('Ders'):<14} {bold('Dosya'):>6}  {bold('Boyut')}")
    print("  " + cyan("─" * 36))
    for course, s in sorted(course_stats.items(), key=lambda x: -x[1]["bytes"]):
        mb = f"{s['bytes']/1_048_576:.1f} MB"
        print(f"  {yellow(course):<22} {s['count']:>5}  {mb:>8}")

    activity_log = CONFIG_DIR / "activity.log"
    if activity_log.exists():
        try:
            lines = activity_log.read_text().strip().splitlines()
            for line in reversed(lines):
                entry = json.loads(line)
                if entry.get("action") == "sync_end":
                    t = entry["time"][:16].replace("T", " ")
                    d = entry["detail"]
                    print(f"\n  {bold('Son sync')}  : {dim(t)}  "
                          f"{green(str(d.get('ok',0)) + ' indirildi')}")
                    break
        except Exception:
            pass
    print()
    pause()


# ─── Log görüntüleyici ────────────────────────────────────────
def screen_log():
    from utils.paths import CONFIG_DIR
    import json

    header("Aktivite Logu")

    activity_log = CONFIG_DIR / "activity.log"
    if not activity_log.exists():
        print(f"  {dim('Log dosyası henüz oluşmadı.')}")
        pause()
        return

    try:
        lines = activity_log.read_text().strip().splitlines()
    except Exception as e:
        print(f"  {red(f'Log okunamadı: {e}')}")
        pause()
        return

    entries = []
    for line in lines:
        try:
            entries.append(json.loads(line))
        except Exception:
            continue

    recent = entries[-30:]

    print(f"  {bold('Zaman'):<22} {bold('Aksiyon'):<18} {bold('Detay')}")
    print("  " + cyan("─" * 70))

    ACTION_COLORS = {
        "sync_start":     dim,
        "sync_end":       green,
        "download_start": dim,
        "download_end":   green,
    }

    for e in reversed(recent):
        t      = e.get("time", "")[:16].replace("T", " ")
        action = e.get("action", "")
        detail = e.get("detail", {})

        if action == "sync_end":
            d_str = f"✅{detail.get('ok',0)} ⬛{detail.get('skipped',0)} ❌{detail.get('failed',0)}"
        elif action == "download_end":
            d_str = f"✅{detail.get('ok',0)} ⬛{detail.get('skipped',0)} ❌{detail.get('failed',0)}"
        elif action == "sync_start":
            d_str = f"force={detail.get('force', False)}"
        elif action == "download_start":
            d_str = f"seçilen={detail.get('selected', 0)}"
        else:
            d_str = str(detail)[:40]

        color  = ACTION_COLORS.get(action, str)
        print(f"  {dim(t):<22} {color(action):<27} {dim(d_str)}")

    print(f"\n  {dim(f'Son {len(recent)} kayıt gösteriliyor.')}")
    print()
    pause()


# ─── Dışa Aktar ───────────────────────────────────────────────
def cmd_export(token):
    import json
    from pathlib import Path
    from core.api import get_active_courses
    from utils.paths import MANIFEST_FILE
    from core.config import get_download_dir
    from utils.spinner import Spinner
    import datetime

    header("Dışa Aktar")
    print(f"  {bold('Format seç')}:")
    fmt_idx = menu(["Markdown (.md)", "JSON (.json)", "İkisi de"])
    if fmt_idx == -1:
        return

    with Spinner("Dersler alınıyor..."):
        courses = get_active_courses(token)

    dl_dir = get_download_dir()
    now    = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    ts     = datetime.datetime.now().strftime("%Y%m%d_%H%M")

    course_data = []
    for c in courses:
        code  = c.get("courseCode", "?")
        name  = c.get("name", "").strip()
        prog  = c.get("progress", 0)
        course_path = dl_dir / code
        downloaded  = []
        if course_path.exists():
            for f in sorted(course_path.rglob("*")):
                if f.is_file():
                    downloaded.append({
                        "path": str(f.relative_to(dl_dir)),
                        "size": f.stat().st_size,
                        "week": f.parent.name,
                    })
        course_data.append({
            "code": code, "name": name,
            "progress": prog, "downloaded": downloaded,
        })

    # OBİS verileri — önbellekten yükle (bağlantı gerektirmez)
    from core import cache as _cache
    from core.config import get as _cfg_get
    lang = _cfg_get("language") or "tr"

    obis_export = {}
    for key in ["sinav", "notlar", "transkript", "devamsizlik", "program"]:
        data, updated_at = _cache.load(key)
        if data:
            obis_export[key] = {"data": data, "cached_at": updated_at}

    def to_markdown() -> str:
        is_tr = (lang == "tr")
        lines = [
            ("# ALMS Ders Materyali İndex" if is_tr else "# ALMS Course Material Index"), "",
            f"{'Oluşturuldu' if is_tr else 'Exported'}: {now}",
            f"{'İndirme klasörü' if is_tr else 'Download folder'}: `{dl_dir}`", "", "---", "",
        ]
        # Ders dosyaları
        lines.append("## " + ("Ders Dosyaları" if is_tr else "Course Files") + "\n")
        for c in course_data:
            lines += [f"### {c['code']} — {c['name']}", ""]
            lines.append(f"{'İlerleme' if is_tr else 'Progress'}: %{c['progress']}")
            lines.append("")
            if c["downloaded"]:
                week_lbl = "Hafta" if is_tr else "Week"
                file_lbl = "Dosya" if is_tr else "File"
                size_lbl = "Boyut" if is_tr else "Size"
                lines += [f"| {week_lbl} | {file_lbl} | {size_lbl} |",
                          "|-------|-------|-------|"]
                for f in c["downloaded"]:
                    mb = f"{f['size']/1_048_576:.1f} MB"
                    lines.append(f"| {f['week']} | `{Path(f['path']).name}` | {mb} |")
            else:
                lines.append("*" + ("Henüz indirilmedi" if is_tr else "Not downloaded yet") + "*")
            lines.append("")
        # OBİS bölümü
        if obis_export:
            lines += ["", "---", "",
                      "## " + ("OBİS Akademik Veriler" if is_tr else "OBIS Academic Data"), ""]
            _sinav = obis_export.get("sinav")
            if _sinav:
                lines.append("### " + ("Sınav Takvimi" if is_tr else "Exam Schedule"))
                lines.append(f"\n*{'Önbellek' if is_tr else 'Cache'}: {(_sinav['cached_at'] or '')[:16]}*\n")
                lines += ["| " + ("Ders" if is_tr else "Course") +
                          " | " + ("Tür" if is_tr else "Type") +
                          " | " + ("Tarih" if is_tr else "Date") +
                          " | " + ("Saat" if is_tr else "Time") + " |",
                          "|-------|------|-------|------|"]
                for s in _sinav["data"]:
                    lines.append(f"| {s.get('kod','')} | {s.get('tur','')} | {s.get('tarih','')} | {s.get('saat','')} |")
                lines.append("")
            _notlar = obis_export.get("notlar")
            if _notlar:
                lines.append("### " + ("Ders Notları" if is_tr else "Grades"))
                lines.append(f"\n*{'Önbellek' if is_tr else 'Cache'}: {(_notlar['cached_at'] or '')[:16]}*\n")
                for donem in _notlar["data"]:
                    lines.append(f"#### {donem.get('donem','')}\n")
                    lines += ["| " + ("Ders" if is_tr else "Course") +
                              " | Vize | Final | Harf |",
                              "|-------|------|-------|------|"]
                    for d in donem.get("dersler", []):
                        lines.append(f"| {d.get('kod','')} {d.get('ad','')[:20]} | {d.get('vize','')} | {d.get('final','')} | {d.get('harf','')} |")
                    lines.append("")
            _devamsizlik = obis_export.get("devamsizlik")
            if _devamsizlik:
                lines.append("### " + ("Devamsızlık" if is_tr else "Attendance"))
                lines.append(f"\n*{'Önbellek' if is_tr else 'Cache'}: {(_devamsizlik['cached_at'] or '')[:16]}*\n")
                for row in _devamsizlik["data"]:
                    if isinstance(row, dict):
                        lines.append(f"- {row.get('ders','?')}: {row.get('devamsizlik','?')}")
                lines.append("")
        return "\n".join(lines)

    def to_json() -> str:
        return json.dumps({
            "exported_at": now,
            "download_dir": str(dl_dir),
            "courses": course_data,
            "obis": obis_export,
        }, ensure_ascii=False, indent=2)

    saved = []
    dl_dir.mkdir(parents=True, exist_ok=True)

    if fmt_idx in (0, 2):
        p = dl_dir / f"alms_index_{ts}.md"
        p.write_text(to_markdown(), encoding="utf-8")
        saved.append(str(p))
    if fmt_idx in (1, 2):
        p = dl_dir / f"alms_index_{ts}.json"
        p.write_text(to_json(), encoding="utf-8")
        saved.append(str(p))

    print(f"\n  {green('✅')} Dışa aktarıldı:")
    for p in saved:
        print(f"  {dim('📄')} {p}")
    pause()


def _token_warning(token, username):
    from core.auth import get_active_session
    active = get_active_session()
    if not active:
        return
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc)
    exp = datetime.fromisoformat(active["expires"])
    if exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)
    mins = int((exp - now).total_seconds() / 60)
    if mins <= 30:
        print(f"  {yellow(f'⚠️  Token {mins} dk sonra sona erecek.')}\n")


def _cache_age_warning():
    """Önbellekte 48+ saat eski veri varsa ana menüde uyarı göster."""
    try:
        from core import cache as _cache
        from core.config import get
        lang = get("language") or "tr"
        stale = [e for e in _cache.status() if e["exists"] and (e["age_hours"] or 0) > 48]
        if not stale:
            return
        n = len(stale)
        if lang == "tr":
            msg = f"💾  Önbellek: {n} veri 48+ saat eski — alms cache --guncelle"
        else:
            msg = f"💾  Cache: {n} item(s) 48h+ old — alms cache --guncelle"
        print(f"  {dim(msg)}\n")
    except Exception:
        pass


# ─── Güncelleme kontrolü ──────────────────────────────────────
# Güncelleme kontrolü — thread sonucu burada tutulur
_update_result: tuple | None = None   # (has_update, count, remote_ver)
_update_thread = None

def _start_update_check_bg():
    """
    git fetch --dry-run'ı daemon thread'de başlatır.
    Menü görünmeden ÖNCE çağrılır, menü açılırken arka planda çalışır.
    """
    import threading

    global _update_thread, _update_result

    def _run():
        global _update_result
        try:
            from utils.version import check_update_available
            _update_result = check_update_available()
        except Exception:
            _update_result = (False, 0, "")

    _update_thread = threading.Thread(target=_run, daemon=True)
    _update_thread.start()


_update_check_done = False  # menü oturumu boyunca bir kez göster

def _check_and_prompt_update():
    """
    Arka plan thread'in sonucunu okur ve kullanıcıya gösterir.
    Thread henüz bitmemişse max 2 saniye bekler — sonra geçer.
    """
    global _update_check_done, _update_thread, _update_result

    if _update_check_done:
        return
    _update_check_done = True

    try:
        # Thread sonucunu bekle (max 2s — timeout'ta sessiz geç)
        if _update_thread and _update_thread.is_alive():
            _update_thread.join(timeout=2.0)

        if not _update_result:
            return

        has_update, count, remote_ver = _update_result
        if not has_update:
            return

        from utils.version import get_current_version
        rv  = f" → v{remote_ver}" if remote_ver else ""
        cur = get_current_version()
        print(f"  {yellow('⬆️')}  {bold(f'{count} güncelleme mevcut')}  "
              f"{dim(f'v{cur}{rv}')}")
        print()

        try:
            r = input(f"  Şimdi güncellensin mi? [{green('E')}/{dim('H')}]: ").strip().lower()
        except (KeyboardInterrupt, EOFError):
            print()
            return

        if r in ("e", "y", "evet", "yes", "1"):
            from core.updater import perform_update
            perform_update()
            print(f"  {dim('Uygulamayı yeniden başlatın: alms')}")
            import sys
            sys.exit(0)
        else:
            print(f"  {dim('Güncelleme ertelendi. Manuel: alms update')}\n")
    except Exception:
        pass


# ─── Notlar ekranı ────────────────────────────────────────────
def screen_notlar():
    header(_t("opt_notlar"))
    from utils.spinner import Spinner
    with Spinner("OBİS bağlanıyor..."):
        from core.obis import get_session
        session = get_session()
    if not session:
        from core import cache as _cache
        cached, updated_at = _cache.load("notlar")
        if cached:
            print(f"\n  {yellow('⚠')}  {_t('cache_offline_hint')}")
            if updated_at:
                print(f"  {dim(updated_at[:16].replace('T', ' '))}")
            print()
            from core.obis import print_notlar
            print_notlar(cached)
        else:
            print(f"\n  {dim(_t('cache_no_data'))}")
        pause()
        return
    with Spinner("Notlar alınıyor..."):
        from core.obis import get_notlar
        notlar = get_notlar(session)
    if notlar:
        from core import cache as _cache
        _cache.save("notlar", notlar)
    from core.obis import print_notlar
    print_notlar(notlar)

    # Final simülasyonu opsiyonu
    try:
        r = input(f"  {dim('Final simülasyonu göster? [e/H]: ')}").strip().lower()
    except (KeyboardInterrupt, EOFError):
        print()
        pause()
        return
    if r in ("e", "y", "evet", "yes", "1"):
        from core.obis import simulate_final_grades, print_final_simulation
        print_final_simulation(simulate_final_grades(notlar))
    pause()


# ─── Devamsızlık ekranı ───────────────────────────────────────
def screen_devamsizlik():
    header(_t("opt_devamsizlik"))
    from utils.spinner import Spinner
    with Spinner("OBİS bağlanıyor..."):
        from core.obis import get_session
        session = get_session()
    if not session:
        from core import cache as _cache
        cached, updated_at = _cache.load("devamsizlik")
        if cached:
            print(f"\n  {yellow('⚠')}  {_t('cache_offline_hint')}")
            if updated_at:
                print(f"  {dim(updated_at[:16].replace('T', ' '))}")
            print()
            from core.obis import print_devamsizlik
            print_devamsizlik(cached)
        else:
            print(f"\n  {dim(_t('cache_no_data'))}")
        pause()
        return
    with Spinner("Devamsızlık alınıyor..."):
        from core.obis import get_devamsizlik, print_devamsizlik
        devamsizlik = get_devamsizlik(session)
    if devamsizlik:
        from core import cache as _cache
        _cache.save("devamsizlik", devamsizlik)
    print_devamsizlik(devamsizlik)
    pause()


# ─── Çevrimdışı Önbellek ekranı ──────────────────────────────
def screen_cache(token: str):
    """Çevrimdışı önbellek yönetimi."""
    from core import cache as _cache

    while True:
        header(_t("cache_title"))
        st = _cache.status()

        print(f"  {bold(_t('cache_status_title'))}\n")
        for entry in st:
            if entry["exists"]:
                h = entry["age_hours"]
                age_str = f"{h:.0f}h" if h is not None else "?"
                freshness = green(_t("cache_fresh")) if not entry["stale"] else yellow(_t("cache_stale"))
                ts = (entry["updated_at"] or "")[:16].replace("T", " ")
                ago_label = _t("cache_ago")
                print(f"  {cyan('●')} {entry['label']:<20} {freshness:<20} {dim(ts)} {dim(f'({age_str} {ago_label})')}")
            else:
                print(f"  {dim('○')} {dim(entry['label']+'  — '+_t('cache_empty'))}")

        print()
        opts = [
            _t("cache_update"),
            _t("cache_clear"),
            _t("back"),
        ]
        idx = menu(opts)

        if idx == 0:
            header(_t("cache_title"))
            from utils.spinner import Spinner
            print(f"  {_t('cache_session_needed')}\n")
            from core.obis import get_session
            with Spinner(_t("cache_connecting")):
                session = get_session()
            if not session:
                print(f"  {red('❌')} {_t('cache_session_failed')}")
                pause()
                continue
            print(f"  {dim(_t('cache_fetching'))}\n")
            results = _cache.fetch_all(session, token)
            ok = sum(1 for v in results.values() if v is not False)
            total = len(results)
            for k, success in results.items():
                icon = green("✅") if success else (dim("➖") if success is None else red("❌"))
                ek = dim("  (OBİS'te henüz açıklanmamış)") if success is None else ""
                print(f"  {icon} {_cache.get_label(k)}{ek}")
            print(f"\n  {bold(f'{ok}/{total}')} {_t('cache_done')}")
            pause()

        elif idx == 1:
            header(_t("cache_title"))
            if yn(_t("cache_clear_confirm"), default=False):
                removed = _cache.clear()
                print(f"  {green('✅')} {removed} {_t('cache_files_deleted')}")
            pause()

        else:
            break


# ─── Dosyalar alt menüsü ──────────────────────────────────────
def _do_sync_menu(token):
    """Menu içi sync — run_main_menu ve screen_dosyalar tarafından paylaşılır."""
    from core.api import get_active_courses
    from core.downloader import collect_files, download_all, sync_manifest_with_disk
    from utils.logger import log_action
    from utils.notify import send as notify
    from utils.spinner import Spinner
    from core.config import get as cfg_get
    header(_t("opt_sync"))
    sync_manifest_with_disk()
    log_action("sync_start", {"force": False})
    if cfg_get("notify_desktop"):
        notify("ALMS Sync", "Yeni dosyalar taranıyor...")
    with Spinner("Dersler taranıyor..."):
        courses = get_active_courses(token)
        files   = collect_files(token, courses, dedup=True)
    if not files:
        print(f"  {dim('Yeni dosya yok.')}")
        log_action("sync_end", {"found": 0})
    else:
        print(f"  {green(str(len(files)))} yeni dosya bulundu\n")
        result = download_all(token, files, only_new=True)
        log_action("sync_end", {
            "found": len(files), "ok": result["ok"],
            "skipped": result["skipped"], "failed": result["failed"],
        })
        print(f"\n  {green('✅')} {result['ok']} indirildi  "
              f"{dim('⬛')} {result['skipped']} atlandı  "
              f"{red('❌')} {result['failed']} başarısız")
        if cfg_get("notify_desktop"):
            msg = f"{result['ok']} dosya indirildi"
            if result["failed"]:
                msg += f", {result['failed']} başarısız"
            notify("ALMS Sync Tamamlandı", msg)
    pause()


def screen_dosyalar(token):
    while True:
        header(_t("opt_files"))
        opts = [
            _t("opt_sync"),
            _t("opt_download"),
            _t("opt_list"),
            _t("opt_today"),
            _t("opt_open"),
            _t("opt_export"),
            _t("back"),
        ]
        idx = menu(opts)
        if idx == 0:
            _do_sync_menu(token)
        elif idx == 1:
            screen_download(token)
        elif idx == 2:
            screen_list_courses(token)
        elif idx == 3:
            screen_today(token)
        elif idx == 4:
            cmd_open()
            pause()
        elif idx == 5:
            cmd_export(token)
        else:
            break


# ─── Akademik alt menüsü ──────────────────────────────────────
def screen_akademik(token, username):
    while True:
        header(_t("opt_academic"))
        opts = [
            _t("opt_sinav"),
            _t("opt_notlar"),
            _t("opt_transkript"),
            _t("opt_program"),
            _t("opt_devamsizlik"),
            _t("opt_duyurular"),
            _t("opt_takvim_lms"),
            _t("opt_konular"),
            _t("opt_cache"),
            _t("back"),
        ]
        idx = menu(opts)
        if idx == 0:
            screen_sinav()
        elif idx == 1:
            screen_notlar()
        elif idx == 2:
            screen_transkript()
        elif idx == 3:
            screen_program()
        elif idx == 4:
            screen_devamsizlik()
        elif idx == 5:
            screen_duyurular(token)
        elif idx == 6:
            screen_takvim(token)
        elif idx == 7:
            screen_konular(token, username)
        elif idx == 8:
            screen_cache(token)
        else:
            break


# ─── Durum & Raporlar alt menüsü ──────────────────────────────
def screen_raporlar(token, username):
    while True:
        header(_t("opt_reports"))
        opts = [
            _t("opt_status"),
            _t("opt_stats"),
            _t("opt_log"),
            _t("back"),
        ]
        idx = menu(opts)
        if idx == 0:
            screen_status(token, username)
        elif idx == 1:
            screen_stats()
        elif idx == 2:
            screen_log()
        else:
            break


# ─── Bildirim Otomasyonu ─────────────────────────────────────
def screen_notify_settings():
    from utils.scheduler import add_notify_schedule, remove_notify_schedule, get_notify_schedule_status
    from utils.paths import CONFIG_DIR

    while True:
        header(_t("notify_title"))
        st = get_notify_schedule_status()
        status_str = green(_t("notify_status_on")) if st else dim(_t("notify_status_off"))
        print(f"  {bold(_t('auto_status'))}: {status_str}")
        if st:
            print(f"  {dim(st)}")
        print()

        opts = [
            _t("notify_enable"),
            _t("notify_disable"),
            _t("notify_reset"),
            _t("back"),
        ]
        idx = menu(opts)

        if idx == 0:
            raw = ask(_t("notify_interval"), "1")
            h = int(raw) if raw.isdigit() and 1 <= int(raw) <= 24 else 1
            ok = add_notify_schedule(interval_hours=h, log_path=str(CONFIG_DIR / "notify.log"))
            print(f"\n  {green('✅') if ok else red('❌')} "
                  f"{_t('notify_every')} {h}h — alms notify-check --quiet")
            pause()

        elif idx == 1:
            ok = remove_notify_schedule()
            print(f"\n  {green('✅ ' + _t('notify_disabled')) if ok else red('❌ ' + _t('notify_error'))}")
            pause()

        elif idx == 2:
            from core.notifier import reset_state
            reset_state()
            print(f"\n  {green('✅')} {_t('notify_reset_done')}")
            pause()

        else:
            break


# ─── Ayarlar alt menüsü ───────────────────────────────────────
def screen_ayarlar(token):
    while True:
        header(_t("opt_settings"))
        opts = [
            _t("opt_settings"),
            _t("opt_auto"),
            _t("opt_notify_auto"),
            _t("back"),
        ]
        idx = menu(opts)
        if idx == 0:
            screen_settings()
        elif idx == 1:
            screen_auto(token)
        elif idx == 2:
            screen_notify_settings()
        else:
            break


# ─── Ana menü ─────────────────────────────────────────────────
def run_main_menu(token, username):
    _start_update_check_bg()

    while True:
        header(show_quote=True)
        print(f"  {bold('👤')} {green(username)}\n")
        _token_warning(token, username)
        _cache_age_warning()
        _check_and_prompt_update()

        opts = [
            _t("opt_files"),       # 0 — Dosyalar
            _t("opt_academic"),    # 1 — Akademik
            _t("opt_reports"),     # 2 — Durum & Raporlar
            _t("opt_settings"),    # 3 — Ayarlar
            red(_t("opt_exit")),   # 4 — Çıkış
        ]
        idx = menu(opts)

        if idx == 0:
            screen_dosyalar(token)
        elif idx == 1:
            screen_akademik(token, username)
        elif idx == 2:
            screen_raporlar(token, username)
        elif idx == 3:
            screen_ayarlar(token)
        else:
            break
