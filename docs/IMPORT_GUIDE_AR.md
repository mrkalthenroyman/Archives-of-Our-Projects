# دليل استيراد الأرشيف إلى GitHub

هذا المستودع جاهز الآن من ناحية الهيكل والفهرس وأداة التنظيم. بقي نقل الملفات الفعلية من ملف ZIP الذي حمّلته إلى نسخة محلية من المستودع؛ أداة GitHub المتاحة هنا لا توفر قناة لرفع 1,096 ملفاً ثنائياً دفعة واحدة من مكتبة ChatGPT، لذلك جهزت سكربتاً ينفذ النقل محلياً مع الحفاظ على الملفات والتحقق من بصماتها.

## 1. المتطلبات

- Git for Windows أو Git داخل MSYS2.
- Python 3.10 أو أحدث.
- ملف التصدير: `ChatGPT_Library_Export_2026-12-31.zip`.

## 2. استنساخ المستودع

افتح Git Bash أو MSYS2 UCRT64 ونفّذ:

```bash
git clone https://github.com/mrkalthenroyman/Archives-of-Our-Projects.git
cd Archives-of-Our-Projects
git switch -c import/chatgpt-library-2026-12-31
```

## 3. تنظيم محتويات ZIP

شغّل السكربت الموجود في المستودع، مع تعديل مسار ZIP إذا كان في مكان آخر:

```bash
python tools/organize_chatgpt_export.py \
  --archive "/c/Users/<YOUR_WINDOWS_USER>/Downloads/ChatGPT_Library_Export_2026-12-31.zip" \
  --repo .
```

يمكن في PowerShell استخدام مسار Windows المعتاد، مثلاً:

```powershell
python .\tools\organize_chatgpt_export.py --archive "$HOME\Downloads\ChatGPT_Library_Export_2026-12-31.zip" --repo .
```

السكربت لا يرفع ملف ZIP الخارجي نفسه. بل يقرأه بأمان، ويوزع ملفاته داخل مجلدات المشروع، ويحتفظ بالأرشيفات الداخلية كما هي.

## 4. مراجعة ما تم قبل الرفع

```bash
git status --short
```

راجع خصوصاً:

- `90-Needs-Classification/`: ملفات لم يكن اسمها كافياً لتحديد المشروع دون تخمين.
- `00-Metadata/FILE_CATALOG.csv`: خريطة كل ملف إلى مساره الجديد.
- `00-Metadata/MANIFEST_SHA256.txt`: بصمات SHA-256 الجديدة.
- `00-Metadata/ARCHIVE_IMPORT_REPORT.json`: ملخص الاستيراد وأعداد الملفات.

لا تحذف مجلد المراجعة ولا تغيّر أسماء النسخ المختلفة قبل مراجعتها.

## 5. إنشاء commit ورفع فرع الاستيراد

```bash
git add 00-Metadata 01-Corp_Engine 02-miniaudio 03-Carnivores 04-Other-Projects 90-Needs-Classification
git commit -m "archive: import organized project library"
git push -u origin import/chatgpt-library-2026-12-31
```

بعد نجاح الرفع، افتح Pull Request من فرع `import/chatgpt-library-2026-12-31` إلى `main`. الأفضل أن نراجع الفهرس ومجلد `90-Needs-Classification` قبل الدمج.

## ملاحظات مهمة

- الاستيراد يحافظ على الملفات ذات الأسماء المتشابهة والنسخ القديمة؛ لا يجري حذفاً تلقائياً أو دمجاً بناءً على الاسم.
- الملفات الثنائية الكبيرة تبقى كما هي. أكبر ملف في فهرس المصدر يقارب 26 MB، ولذلك لا يتجاوز حد GitHub البالغ 100 MiB للملف الواحد، لكن الرفع عبر Git محلياً مطلوب بدلاً من واجهة المتصفح.
- لا ترفع ZIP الخارجي بعد استخراج المحتويات؛ ذلك سيكرر المساحة بلا فائدة.
- لا تنفذ `git push --force`.
