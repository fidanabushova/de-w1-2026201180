# AI istifadəsi

**Alət:** Claude (Anthropic).

**Harada istifadə olunub:**
- `src/` qovluğundakı skriptlərin kodu (generator funksiyası, format benchmark-ı, pandas chunksize və DuckDB müqayisəsi) və addım-addım təlimat AI ilə hazırlanıb.
- `REPORT.md` və `DECISIONS.md` üçün şablon mətn və Word faylını yaradan skript (`src/make_word.py`) AI ilə hazırlanıb.

- İcra mərhələsində Claude Code (AI agent) mənim kompüterimdə işlədi: venv-i qurdu, datanı mənim ID-imlə yaratdı, skriptləri işlətdi, PowerShell pəncərələrinin ekran görüntülərini çəkdi, `REPORT.md` və `DECISIONS.md`-dəki rəqəmləri bu nəticələrdən doldurdu və commit-ləri etdi.

**Özüm etdiklərim:**
- Bütün işin mənim kompüterimdə, mənim ID-imlə aparılmasını təmin etdim.
- Nəticələri, hesabatı və kodu yoxladım və müdafiəyə hazırlaşdım.

**Müdafiədə izah etməli olduğum yerlər:** `read_rows()` generator funksiyası, `parse_amount()`, `csv.reader`-in dırnaqları necə emal etdiyi, pandas chunk-larının necə toplandığı və float fərqinin səbəbi.
