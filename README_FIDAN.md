# Həftə 1 — Fidan Abuşova üçün addım-addım təlimat

Bu paketdə tapşırığın kodu hazırdır. Datanı, nəticələri, ekran görüntülərini və commit-ləri **siz öz kompüterinizdə** yaradırsınız. Bunun səbəbi tapşırığın qaydasıdır: ekranda sizin `whoami` və `date` nəticəniz görünməlidir, rəqəmlər isə sizin ID-nizlə yaradılan datadan çıxmalıdır.

Bütün iş təxminən 40–60 dəqiqə çəkir.

---

## 0. Hazırlıq (bir dəfə)

1. **Python 3.12** quraşdırın: https://www.python.org/downloads/ — quraşdırmada **"Add python.exe to PATH"** qutusunu mütləq işarələyin.
2. **Git** quraşdırın: https://git-scm.com/download/win (bütün seçimləri olduğu kimi saxlayın).
3. Bu qovluğu Masaüstünə köçürün və adını dəyişin: **`de-w1-M2026201180`**.
4. **ID-ni yoxlayın:** `src\common.py` faylını Notepad ilə açın. Birinci sətirlərdə `STUDENT_ID = "M2026201180"` yazılıb. ID-niz fərqlidirsə, burada düzəldin. Bütün skriptlər ID-ni yalnız buradan götürür.
5. Qovluğu açın, ünvan sətrinə `powershell` yazıb Enter basın. PowerShell bu qovluqda açılacaq.

Əmrlərin hamısını bu PowerShell pəncərəsində işlədin.

```powershell
git init -b main
git config user.name "Fidan Abuşova"
git config user.email "sizin-github-emailiniz@example.com"
```

> **Ekran görüntüsü necə çəkilir:** `Win + Shift + S` basın, PowerShell pəncərəsini seçin. Şəkli Paint-ə yapışdırıb (`Ctrl + V`) `screenshots` qovluğunda göstərilən adla saxlayın. Hər ekrandan əvvəl `.\ekran.ps1` işlədin: o, ID-ni, `whoami` və `date` nəticəsini çap edir.

---

## Addım 1 — Mühit

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

`Activate.ps1` "running scripts is disabled" xətası versə, əvvəlcə bunu işlədin, sonra yenidən cəhd edin:
```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

**Ekran `screenshots\01_muhit.png`:**
```powershell
cls; .\ekran.ps1; python --version; pip list | Select-Object -First 10
```

**Commit 1:**
```powershell
git add .gitignore requirements.txt gen_w1.py ekran.ps1
git commit -m "Mühit: venv, requirements.txt, .gitignore və generator"
```

## Addım 2 — Data

```powershell
mkdir data; cd data; python ..\gen_w1.py 2026201180; cd ..
```
(ID-niz fərqlidirsə, `2026201180` əvəzinə öz ID-nizin rəqəmlərini yazın.)

**Ekran `screenshots\02_data.png`:**
```powershell
cls; .\ekran.ps1; Get-Content data\sales_2026201180.csv -TotalCount 5; python src\data_info.py
```

**Commit 2:**
```powershell
git add src\common.py src\data_info.py
git commit -m "Data: ortaq parametrlər və sətir sayı/ölçü skripti"
```

## Addım 3 — Generator ilə emal

**Ekran `screenshots\03_generator.png`:**
```powershell
cls; .\ekran.ps1; python src\agg_generator.py
```

**Commit 3:**
```powershell
git add src\agg_generator.py
git commit -m "Generator ilə sətir-sətir aqreqasiya, vergüllü amount düzəlişi, tracemalloc"
```

## Addım 4 — Formatlar (1–2 dəqiqə çəkir)

**Ekran `screenshots\04_formatlar.png`:**
```powershell
cls; .\ekran.ps1; python src\formats.py
```

**Commit 4:**
```powershell
git add src\formats.py
git commit -m "Formatlar: JSONL, Parquet snappy/zstd çevirmə və 3 ölçmə ilə benchmark"
```

## Addım 5 — Üç üsul

**Ekran `screenshots\05_uc_usul.png`:**
```powershell
cls; .\ekran.ps1; python src\three_methods.py
```

**Commit 5:**
```powershell
git add src\three_methods.py
git commit -m "Üç üsul: generator, pandas chunksize, DuckDB — nəticə, müddət və yaddaş"
```

## Addım 6 — Məsləhətlər və hesabat

**Ekran `screenshots\06_meslehetler.png`:**
```powershell
cls; .\ekran.ps1; python src\tips.py
```

Sonra `REPORT.md` və `DECISIONS.md` fayllarını açın. `____` olan yerləri **öz ekranlarınızdakı rəqəmlərlə** doldurun. Hər boşluğun yanında rəqəmin hansı skriptdən götürüləcəyi yazılıb. Bütün rəqəmlər sizin datanızdan olmalıdır, müəllim onları sizin ID-nizlə yoxlayır.

**Commit 6 və 7:**
```powershell
git add src\tips.py
git commit -m "Məsləhətlər: DuckDB DESCRIBE, pandas tipləri və Parquet metadata"
git add REPORT.md DECISIONS.md AI_USAGE.md README_FIDAN.md src\make_word.py
git commit -m "Hesabat: REPORT, DECISIONS, AI_USAGE"
git add screenshots
git commit -m "Ekran görüntüləri: addım 1–6"
```

**Ekran `screenshots\07_git.png`:**
```powershell
cls; .\ekran.ps1; git log --oneline; git status --short --ignored
```
```powershell
git add screenshots\07_git.png
git commit -m "Ekran görüntüsü: git log"
```

## Addım 7 — GitHub

1. https://github.com/new səhifəsində **`de-w1-M2026201180`** adlı **Public** repozitoriya yaradın (README əlavə etməyin).
2. PowerShell-də (`<istifadəçi-adınız>` yerinə GitHub adınızı yazın):
```powershell
git remote add origin https://github.com/<istifadəçi-adınız>/de-w1-M2026201180.git
git push -u origin main
```
3. Brauzerdə GitHub girişi açılsa, daxil olun.
4. Classroom-da linki əlavə edib **Turn in** basın.

---

## Addım 8 — Word faylı

Bütün ekranlar `screenshots` qovluğunda olandan və GitHub-a push edəndən sonra:
```powershell
python src\make_word.py
```
Qovluqda **`Hefte1_M2026201180.docx`** yaranır (təxminən 7 səhifə). İçində:
- adınız, ID-niz, qrupunuz, GitHub linkiniz (repozitoriyadan avtomatik götürülür) və tarix;
- 7 bölmə, hər birində qısa izah, cədvəl və sizin ekran görüntünüz;
- hesabat (a, b, c) və qərarların qısa xülasəsi.

Bütün rəqəmlər **sizin datanızdan və `results` qovluğundakı nəticələrinizdən** avtomatik götürülür. Ona görə addım 4 və 5-in skriptləri əvvəlcə işlədilməlidir. Ekran çatışmırsa və ya `REPORT.md`-də `____` qalıbsa, skript xəbərdarlıq edir. Word faylı GitHub-a yüklənmir (`.gitignore`), onu ayrıca göndərə bilərsiniz.

---
## Müdafiəyə hazırlıq (vacib)

Müəllim kodda kiçik bir dəyişiklik istəyəcək. Bunları başa düşdüyünüzə əmin olun:
- `src\agg_generator.py`: `read_rows()` generator funksiyasıdır (`yield`), faylı bütöv yox, sətir-sətir oxuyur.
- `src\common.py`: `parse_amount()` funksiyası `"12,34"` kimi dəyərləri `12.34`-ə çevirir.
- `csv.reader` dırnaq içindəki vergülü (`"Bakı, Nərimanov"`) ayırıcı saymır, ona görə sütunlar sürüşmür.
- `src\three_methods.py`: pandas `chunksize` ilə hər hissəni ayrıca toplayır, sonra nəticələri birləşdirir. DuckDB eyni işi bir SQL sorğusu ilə görür.
- Məşq üçün `chunksize=100_000` dəyərini dəyişib skripti yenidən işlədin və nəticənin dəyişmədiyini, yalnız müddətin və yaddaşın dəyişdiyini görün.
