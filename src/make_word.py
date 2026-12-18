"""Word hesabatı: ÖZ ekran görüntüləriniz və ÖZ nəticələrinizlə.

Bütün rəqəmlər sizin datanızdan və results/ qovluğundakı nəticələrdən avtomatik götürülür.
İstifadə (addım 1–7 bitəndən və GitHub-a push edəndən sonra):
    python src/make_word.py
Nəticə: Hefte1_<ID>.docx (layihə qovluğunda).
"""
import csv
import datetime
import subprocess
import sys
import tracemalloc

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from common import CSV_PATH, DATA, RESULTS, ROOT, SEED_ID, STUDENT_ID

FULL_NAME = "Fidan Abuşova"
GROUP = "M656a"
FONT = "Calibri"
NAVY, BLUE, GRAY = RGBColor(0x1F, 0x38, 0x64), RGBColor(0x2E, 0x55, 0x97), RGBColor(0x55, 0x55, 0x55)


def az(x, d=2):
    """1234567.891 -> '1 234 567.89'."""
    return f"{x:,.{d}f}".replace(",", " ")


# ------------------------------------------------------------------ nəticələr
def git(*args):
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return ""


def collect():
    for f in ["formats.csv", "three_methods.csv"]:
        if not (RESULTS / f).exists():
            sys.exit(f"results/{f} tapılmadı: əvvəlcə addım 4 və 5-in skriptlərini işlədin.")
    r = {}
    with open(CSV_PATH, encoding="utf-8") as f:
        r["lines"] = sum(1 for _ in f)
    r["rows"] = r["lines"] - 1
    r["size_mb"] = CSV_PATH.stat().st_size / 1024 / 1024
    with open(CSV_PATH, encoding="utf-8") as f:
        r["quoted_example"] = next(line.strip() for line in f if '"Bakı, Nərimanov"' in line)

    from agg_generator import aggregate
    tracemalloc.start()
    totals, stats = aggregate(CSV_PATH)
    r["peak_kb"] = tracemalloc.get_traced_memory()[1] / 1024
    tracemalloc.stop()
    r["cats"] = sorted({c for c, _ in totals})
    r["grand"] = sum(totals.values())
    r["fixed"], r["fixed_sum"], r["examples"] = stats["fixed"], stats["fixed_sum"], stats["examples"]

    with open(RESULTS / "formats.csv", encoding="utf-8") as f:
        r["formats"] = [{k: (v if k == "format" else float(v) if v else None) for k, v in row.items()}
                        for row in csv.DictReader(f)]
    with open(RESULTS / "three_methods.csv", encoding="utf-8") as f:
        r["methods"] = {row[""]: {k: float(v) for k, v in row.items() if k} for row in csv.DictReader(f)}

    full = {}
    for m in r["methods"]:
        p = RESULTS / f"agg_{m}_full.csv"
        if p.exists():
            with open(p, encoding="utf-8") as f:
                full[m] = {(row["category"], row["store"]): float(row["total_amount"]) for row in csv.DictReader(f)}
    keys = next(iter(full.values())).keys() if full else []
    r["max_diff"] = max((max(v[k] for v in full.values()) - min(v[k] for v in full.values()) for k in keys), default=0.0)

    import duckdb
    import pyarrow.parquet as pq
    desc = duckdb.sql(f"DESCRIBE SELECT * FROM '{CSV_PATH.as_posix()}'").fetchall()
    r["amount_type"] = {row[0]: row[1] for row in desc}["amount"]
    md = pq.ParquetFile(DATA / "sales_zstd.parquet").metadata
    st = md.row_group(0).column(3).statistics
    r["row_groups"], r["pq_min"], r["pq_max"] = md.num_row_groups, st.min, st.max

    r["commits"] = len(git("rev-list", "--all").splitlines())
    url = git("remote", "get-url", "origin")
    r["github"] = url.removesuffix(".git") if url else "______________________"
    r["python"] = sys.version.split()[0]
    return r


# ------------------------------------------------------------------ Word köməkçiləri
def shade(cell, fill):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcpr.append(shd)


def borders(table, color="BFBFBF"):
    tblpr = table._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for side in ["top", "left", "bottom", "right", "insideH", "insideV"]:
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "4")
        e.set(qn("w:color"), color)
        b.append(e)
    tblpr.append(b)


class Doc:
    def __init__(self):
        self.d = Document()
        self.fig = 0
        st = self.d.styles
        st["Normal"].font.name = FONT
        st["Normal"].font.size = Pt(11)
        st["Normal"].paragraph_format.space_after = Pt(6)
        for name, size, color, before in [("Title", 20, NAVY, 0), ("Heading 1", 15, NAVY, 18), ("Heading 2", 12, BLUE, 10)]:
            s = st[name]
            s.font.name, s.font.size, s.font.bold, s.font.color.rgb = FONT, Pt(size), True, color
            s.paragraph_format.space_before, s.paragraph_format.space_after = Pt(before), Pt(6)
            s.paragraph_format.keep_with_next = True
            rpr = s.element.get_or_add_rPr()
            fonts = rpr.find(qn("w:rFonts"))
            if fonts is None:
                fonts = OxmlElement("w:rFonts")
                rpr.append(fonts)
            for a in ["w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"]:
                fonts.set(qn(a), FONT)
            for a in ["w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"]:
                fonts.attrib.pop(qn(a), None)
        ppr = st["Title"].element.pPr
        if ppr is not None and ppr.find(qn("w:pBdr")) is not None:
            ppr.remove(ppr.find(qn("w:pBdr")))  # başlıq altındakı xətti sil
        sec = self.d.sections[0]
        sec.page_width, sec.page_height = Cm(21), Cm(29.7)
        sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Cm(2)
        self._footer(sec)

    def _footer(self, sec):
        p = sec.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(f"{FULL_NAME} · {STUDENT_ID} · Həftə 1 · səh. ")
        run.font.size, run.font.color.rgb = Pt(8), RGBColor(0x88, 0x88, 0x88)
        r2 = p.add_run()
        r2.font.size, r2.font.color.rgb = Pt(8), RGBColor(0x88, 0x88, 0x88)
        for tag, text in [("begin", None), (None, "PAGE"), ("end", None)]:
            if tag:
                e = OxmlElement("w:fldChar")
                e.set(qn("w:fldCharType"), tag)
            else:
                e = OxmlElement("w:instrText")
                e.set(qn("xml:space"), "preserve")
                e.text = text
            r2._r.append(e)

    def p(self, *parts, size=None, color=None):
        par = self.d.add_paragraph()
        for part in parts:
            if isinstance(part, tuple):
                kind, text = part
                run = par.add_run(text)
                if kind == "b":
                    run.bold = True
                elif kind == "code":
                    run.font.name, run.font.size = "Consolas", Pt(10)
            else:
                run = par.add_run(part)
            if size:
                run.font.size = Pt(size)
            if color:
                run.font.color.rgb = color
        return par

    def bullet(self, *parts):
        par = self.p(*parts)
        par.style = self.d.styles["List Bullet"]
        par.paragraph_format.space_after = Pt(3)

    def h1(self, t):
        self.d.add_heading(t, level=1)

    def h2(self, t):
        self.d.add_heading(t, level=2)

    def table(self, header, rows, widths_cm, left_cols=1):
        t = self.d.add_table(rows=1 + len(rows), cols=len(header))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        borders(t)
        for r, row in enumerate([header] + rows):
            for c, val in enumerate(row):
                cell = t.cell(r, c)
                cell.width = Cm(widths_cm[c])
                par = cell.paragraphs[0]
                par.paragraph_format.space_after = Pt(0)
                par.alignment = WD_ALIGN_PARAGRAPH.LEFT if c < left_cols else WD_ALIGN_PARAGRAPH.RIGHT
                run = par.add_run(str(val))
                run.font.size = Pt(9.5)
                if r == 0:
                    run.bold = True
                    shade(cell, "DCE6F1")
        self.d.add_paragraph()

    def shot(self, fname, caption):
        path = ROOT / "screenshots" / fname
        self.fig += 1
        if not path.exists():
            self.p(f"[screenshots/{fname} tapılmadı]", color=RGBColor(0xC0, 0, 0))
            return False
        self.d.add_picture(str(path), width=Cm(15.5))
        pic = self.d.paragraphs[-1]
        pic.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pic.paragraph_format.keep_with_next = True
        cap = self.p(f"Şəkil {self.fig}. {caption}", size=9, color=GRAY)
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.runs[0].italic = True
        cap.paragraph_format.space_after = Pt(12)
        return True


# ------------------------------------------------------------------ sənəd
def main():
    r = collect()
    fm = {f["format"].split(" ")[0] if f["format"].startswith("CSV") else f["format"]: f for f in r["formats"]}
    csvf, jsonl, snappy, zstd = fm["CSV"], fm["JSON Lines"], fm["Parquet snappy"], fm["Parquet zstd"]
    best = min([snappy, zstd], key=lambda f: f["size_mb"])
    other = snappy if best is zstd else zstd
    me = r["methods"]
    fastest = min(me, key=lambda m: me[m]["time_s"])
    names = {"generator": "Generator (csv)", "pandas": "pandas chunksize=100 000", "duckdb": "DuckDB"}
    share = r["fixed_sum"] / r["grand"]

    D = Doc()
    D.d.add_heading("Həftə 1 — Fərdi tapşırıq", level=0)
    D.p("Mühit, formatlar və böyük fayllar · Python ilə Data Mühəndisliyi · AzTU", size=12, color=RGBColor(0x44, 0x44, 0x44))
    D.d.add_paragraph()
    for label, value in [("Ad, soyad: ", FULL_NAME), ("Tələbə ID: ", STUDENT_ID), ("Qrup: ", GROUP),
                         ("GitHub repozitoriyası: ", r["github"]),
                         ("Tarix: ", datetime.date.today().strftime("%d.%m.%Y"))]:
        D.p(("b", label), value)
    D.d.add_paragraph()
    D.p(("b", "Qeyd: "), "gen_w1.py ID-ni int() ilə oxuduğu üçün generator ID-nin rəqəm hissəsi ilə işə salındı: ",
        ("code", f"python gen_w1.py {SEED_ID}"),
        " (DECISIONS.md, Q1). Bütün ekran görüntüləri mənim kompüterimdə PowerShell pəncərəsində çəkilib; "
        "hər birində ID, whoami və date görünür.")

    D.h1("1. Mühit")
    D.p("Virtual mühit (.venv) yaradıldı, pandas, pyarrow və duckdb quraşdırıldı, requirements.txt yazıldı. "
        ".gitignore data fayllarını (*.csv, *.jsonl, *.parquet, data/) və .venv-i repozitoriyadan kənarda saxlayır.")
    D.shot("01_muhit.png", "python --version, pip list | head, whoami, date")

    D.h1("2. Data")
    D.table(["Göstərici", "Dəyər"], [
        ["Fayl", CSV_PATH.name], ["Data sətri", az(r["rows"], 0)], ["Sətir (başlıq daxil)", az(r["lines"], 0)],
        ["Ölçü", f"{r['size_mb']:.2f} MB"], ["Kateqoriyalar", ", ".join(r["cats"])],
    ], [6.3, 10.4])
    D.shot("02_data.png", "Generatorun işə salınması, ilk 5 sətir, sətir sayı və ölçü")

    D.h1("3. Generator ilə emal (pandas olmadan)")
    D.p("src/agg_generator.py faylı ", ("code", "read_rows()"),
        " generator funksiyası (yield) ilə faylı sətir-sətir oxuyur və kateqoriya × mağaza üzrə "
        f"{len(r['cats']) * 4} qrupun cəmini hesablayır.")
    D.bullet(("b", f"Ədədə çevrilməyən sətir: {az(r['fixed'], 0)} ({r['fixed'] / r['rows']:.3%}). "),
             "Səbəb: generator ~0.3% ehtimalla onluq nöqtəni vergüllə yazır ("
             + ", ".join(f'"{a}"' for _, a in r["examples"]) + ").")
    D.bullet(("b", "Emal: "), f"vergül nöqtə ilə əvəz olunur və dəyər saxlanılır. Bu sətirlərin cəmi "
             f"{az(r['fixed_sum'])}-dir (ümuminin {share:.3%}-i).")
    D.bullet(("b", "Ümumi məbləğ: "), az(r["grand"]))
    D.bullet(("b", "tracemalloc pik yaddaş: "), f"{r['peak_kb']:.1f} KB (yaddaşda yalnız bir sətir və qrup cəmləri saxlanılır).")
    D.shot("03_generator.png", "Kateqoriya × mağaza aqreqasiyası, vergüllü sətirlər və tracemalloc")

    D.h1("4. Formatlar")
    D.p("Hər müddət 3 ölçmənin ortasıdır (saniyə).")
    D.table(["Format", "Ölçü, MB", "Yazma, s", "Tam oxuma, s", "Yalnız amount, s"],
            [[f["format"], f"{f['size_mb']:.1f}", "—" if f["write_s"] is None else f"{f['write_s']:.2f}",
              f"{f['read_full_s']:.2f}", f"{f['read_amount_s']:.3f}"] for f in r["formats"]],
            [4.6, 2.8, 2.8, 3.2, 3.3])
    D.shot("04_formatlar.png", "JSON Lines, Parquet snappy və zstd benchmark-ı")

    D.h1("5. Üç üsul")
    D.table(["Üsul", "Müddət, s", "tracemalloc, MB", "Pik RSS, MB"],
            [[names.get(m, m), f"{v['time_s']:.2f}", f"{v['tracemalloc_mb']:.1f}", f"{v['peak_rss_mb']:.1f}"]
             for m, v in me.items()], [6.3, 3.4, 3.5, 3.5])
    D.p(f"Üç üsulun nəticəsi {len(r['cats']) * 4} qrupun hamısında 2 onluğa qədər eynidir. Maksimal fərq "
        f"{r['max_diff']:.1e}-dir və float toplamasının ardıcıllığından yaranır (chunk-lar və DuckDB-nin paralel "
        f"thread-ləri). Ən sürətli üsul {names[fastest]}-dir: generatordan "
        f"{me['generator']['time_s'] / me[fastest]['time_s']:.1f} dəfə sürətli. Generator isə ən az yaddaş istifadə edir.")
    D.shot("05_uc_usul.png", "Generator, pandas chunksize və DuckDB müqayisəsi")

    D.h1("6. Hesabat")
    D.h2("(a) Ən səmərəli format")
    D.p(f"Mənim datamda {best['format']} ən səmərəlidir: {best['size_mb']:.1f} MB, yəni CSV-dən "
        f"{csvf['size_mb'] / best['size_mb']:.1f} dəfə, JSONL-dən {jsonl['size_mb'] / best['size_mb']:.0f} dəfə kiçik. "
        f"Tam oxuması {best['read_full_s']:.2f} s-dir (CSV {csvf['read_full_s']:.2f} s, {other['format']} "
        f"{other['read_full_s']:.2f} s). Yalnız amount sütunu Parquet-də {snappy['read_amount_s']:.3f}–"
        f"{zstd['read_amount_s']:.3f} s-də oxunur, CSV-də isə {csvf['read_amount_s']:.3f} s çəkir, "
        "çünki bütün faylı parse etmək lazımdır.")
    D.h2("(b) store sütununda vergül")
    D.p("csv.writer ayırıcı olan dəyəri dırnaq içinə alır: ", ("code", r["quoted_example"]),
        ". csv.reader, pandas və DuckDB dırnaq içindəki vergülü ayırıcı saymır (RFC 4180), ona görə sütunlar sürüşmür.")
    D.h2("(c) Ədədə çevrilməyən sətirlər")
    D.p(f"{az(r['fixed'], 0)} sətrin amount dəyəri vergüllü onluq formatındadır. Sətirlər atılmadı, vergül nöqtə ilə "
        f"əvəz olundu. Onları atsaydıq, ümumi məbləğ {az(r['fixed_sum'])} ({share:.3%}) az çıxardı: "
        f"{az(r['grand'])} əvəzinə {az(r['grand'] - r['fixed_sum'])}.")
    D.h2("Maraqlı məsləhətlər")
    D.p(f"DuckDB DESCRIBE amount sütununu {r['amount_type']} kimi təxmin etdi, çünki {az(r['fixed'], 0)} vergüllü "
        f"dəyər var. Parquet metadata-sında {r['row_groups']} row group və amount üçün min={r['pq_min']}, "
        f"max={r['pq_max']} statistikası görünür.")
    D.shot("06_meslehetler.png", "DuckDB DESCRIBE, pandas tipləri və Parquet metadata")

    D.h1("7. Git tarixçəsi")
    D.p(f"İş {r['commits']} commit-də addım-addım yüklənib. Data faylları və .venv .gitignore ilə "
        "repozitoriyadan kənarda saxlanılır.")
    D.shot("07_git.png", "git log və gizlədilən fayllar")

    D.h1("Qərarlar (DECISIONS.md, qısa)")
    D.bullet(("b", "Q1: "), f"generator ID-nin rəqəm hissəsi ilə ({SEED_ID}) işə salındı, çünki M prefiksi ilə yazılmış ID int() ilə ValueError verir.")
    D.bullet(("b", "Q2: "), f"vergüllü amount düzəldildi, sətirlər atılmadı. Atılsaydı, {az(r['fixed_sum'])} itərdi.")
    D.bullet(("b", "Q3: "), f"{best['format']} seçildi ({best['size_mb']:.1f} MB); {other['format']} "
             f"({other['size_mb']:.1f} MB) və JSONL ({jsonl['size_mb']:.1f} MB) rədd edildi.")
    D.bullet(("b", "Q4: "), "pandas-da chunksize=100 000 seçildi, bütöv read_csv rədd edildi.")
    D.bullet(("b", "Q5: "), f"yaddaş tracemalloc və pik RSS ilə ölçüldü. DuckDB üçün nəticələr "
             f"{me['duckdb']['tracemalloc_mb']:.1f} MB və {me['duckdb']['peak_rss_mb']:.1f} MB oldu.")

    out = ROOT / f"Hefte1_{STUDENT_ID}.docx"
    D.d.save(out)
    print(f"Hazırdır: {out.name}")
    missing = [f for f in ["01_muhit.png", "02_data.png", "03_generator.png", "04_formatlar.png",
                           "05_uc_usul.png", "06_meslehetler.png", "07_git.png"] if not (ROOT / "screenshots" / f).exists()]
    if missing:
        print(f"DİQQƏT, çatışmayan ekranlar: {', '.join(missing)}")
    if "____" in (ROOT / "REPORT.md").read_text(encoding="utf-8"):
        print("DİQQƏT: REPORT.md-də hələ '____' var. Repozitoriya üçün onu da doldurun.")


if __name__ == "__main__":
    main()
