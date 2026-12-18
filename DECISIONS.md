# Qərar jurnalı · M2026201180

## Q1. Generatora hansı ID verilir
- **Seçim:** `python gen_w1.py 2026201180`, yəni ID-nin rəqəm hissəsi.
- **Rədd edilən:** `python gen_w1.py M2026201180`.
- **Niyə:** `gen_w1.py` ID-ni `int(sys.argv[1])` ilə oxuyur, "M" hərfi ilə `ValueError` verir və data yaranmır.

## Q2. Vergüllü `amount` dəyərləri ilə nə edilir
- **Seçim:** `","` → `"."` əvəzləyib saxlamaq.
- **Rədd edilən:** sətirləri atmaq və ya `NaN` saymaq.
- **Niyə:** mənim datamda 3 410 belə sətir var və hamısı düzgün ədəddir. Atsaydım, ümumi məbləğ 110 856.18 (0.293%) az çıxardı.

## Q3. Əsas saxlama formatı
- **Seçim:** Parquet zstd (ən kiçik format, oxuması snappy ilə demək olar eynidir).
- **Rədd edilən:** JSON Lines və digər Parquet variantı.
- **Niyə:** ölçü 5.6 MB (zstd) və 9.0 MB (snappy), tam oxuma 0.07 s və 0.06 s. JSON Lines 112.4 MB-dır və yazılması 7.09 s çəkir.

## Q4. pandas üçün `chunksize`
- **Seçim:** 100 000 sətir.
- **Rədd edilən:** faylı bütöv `read_csv` ilə oxumaq.
- **Niyə:** chunk-larla pik RSS 111.0 MB oldu və faylın ölçüsündən asılı olmayaraq təxminən sabit qalır. Bütöv `read_csv` isə yaddaşı faylla birlikdə böyüdür.

## Q5. Yaddaşı necə ölçmək
- **Seçim:** həm `tracemalloc`, həm də prosesin pik RSS-i, hər üsul ayrı prosesdə.
- **Rədd edilən:** yalnız `tracemalloc`.
- **Niyə:** DuckDB üçün `tracemalloc` 3.4 MB göstərdi, real pik isə 157.4 MB idi. `tracemalloc` C kitabxanalarının yaddaşını görmür.
