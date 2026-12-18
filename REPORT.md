# Həftə 1 — Hesabat · Fidan Abuşova · ID M2026201180

**Data:** `sales_2026201180.csv` (generator `python gen_w1.py 2026201180` ilə; səbəb: DECISIONS.md, Q1).
1 144 420 data sətri (başlıqla 1 144 421), **47.49 MB**. Kateqoriyalar: aptek, avto, elektronika, kitab, kosmetika, mebel; 4 mağaza.
Ümumi məbləğ: **37 898 738.17**. Bütün ölçmələr mənim kompüterimdə aparılıb (Python 3.12.10).

## (a) Hansı format ən səmərəlidir

| Format | Ölçü, MB | Yazma, s | Tam oxuma, s | Yalnız `amount`, s |
|---|---:|---:|---:|---:|
| CSV (mənbə) | 47.5 | — | 0.26 | 0.305 |
| JSON Lines | 112.4 | 7.09 | 0.43 | 0.380 |
| Parquet snappy | 9.0 | 0.40 | 0.06 | 0.006 |
| Parquet zstd | 5.6 | 0.43 | 0.07 | 0.008 |

Hər müddət 3 ölçmənin ortasıdır. Mənim datamda ən səmərəli format **Parquet zstd**-dır: CSV-dən 8.5 dəfə kiçikdir (47.5 ÷ 5.6), tam oxuması təxminən 4 dəfə sürətlidir (0.26 s → 0.07 s). Parquet snappy oxumada bir az daha tezdir (0.06 s), amma 1.6 dəfə böyükdür, ona görə saxlama üçün zstd seçdim. Parquet sütunlu formatdır: yalnız `amount` oxunanda 0.008 s çəkir, CSV-də isə bütün faylı parse etmək lazımdır (0.305 s). JSON Lines ən böyük formatdır, çünki hər sətirdə 5 açar adı təkrarlanır.

## (b) `store` sütunundakı vergül CSV-də necə saxlanılıb
`Bakı, Nərimanov` dəyəri faylda dırnaq içində yazılıb, məsələn: `3,mebel,"Bakı, Nərimanov",9.26,2026-02-24`. Python-un `csv.writer` modulu dəyərdə ayırıcı (vergül) gördükdə onu avtomatik `"..."` içinə alır (RFC 4180). `csv.reader`, pandas və DuckDB dırnaq içindəki vergülü ayırıcı saymır, ona görə sütunlar sürüşmür.

## (c) Ədədə çevrilməyən sətirlər
**3 410 sətir (0.298%)** `float()` ilə çevrilmədi. Nümunələr: id 244 → `11,3`, id 637 → `99,83`, id 1216 → `24,91`. Səbəb: generator təxminən 0.3% ehtimalla onluq nöqtəni vergüllə yazır. Bunlar düzgün ədədlərdir, sadəcə Avropa formatında yazılıb, ona görə sətirləri atmadım: vergülü nöqtə ilə əvəz etdim. Bu sətirlərin cəmi **110 856.18**-dir, yəni ümumi məbləğin **0.293%**-i. Onları atsaydım, ümumi məbləğ 37 787 881.99 olardı (37 898 738.17 − 110 856.18).

## Üç üsulun müqayisəsi

| Üsul | Müddət, s | tracemalloc, MB | Pik RSS, MB |
|---|---:|---:|---:|
| Generator (`csv`) | 8.76 | 0.3 | 78.4 |
| pandas `chunksize=100 000` | 3.27 | 7.2 | 111.0 |
| DuckDB | 0.61 | 3.4 | 157.4 |

Nəticələr 2 onluğa qədər eynidir (24 qrupun hamısında). Maksimal fərq 2.258e-08-dir və float toplamasının ardıcıllığından yaranır. DuckDB ən sürətlidir, generator isə ən az yaddaş istifadə edir. tracemalloc C kitabxanalarının yaddaşını görmür, ona görə pik RSS də ölçülüb.

**Məsləhətlərdən öyrəndiklərim:** DuckDB `DESCRIBE` `amount` sütununu `VARCHAR` kimi göstərdi, çünki vergüllü dəyərlər sütunu mətnə çevirir (pandas da `amount`-u `str` oxudu, 3 410 ədəd olmayan dəyər). Parquet metadata-sında 2 row group və `amount` üçün min=0.2, max=2899.25 statistikası var.
