# دليل استيراد الأرشيف إلى GitHub

هذا المستودع يحتوي على بنية الأرشيف وفهرس المكتبة وأداة تنظيمها. ملفات المكتبة الأصلية متاحة في ZIP كامل واحد، أو في سبعة أجزاء أصغر لتسهيل التنزيل.

## 1. المتطلبات

- Git for Windows أو Git داخل MSYS2.
- Python 3.10 أو أحدث.
- إما ملف ZIP الكامل أو الأجزاء السبعة كلها.

## 2. استنساخ المستودع

افتح Git Bash أو MSYS2 UCRT64 ونفّذ:

\`\`\`bash
git clone https://github.com/mrkalthenroyman/Archives-of-Our-Projects.git
cd Archives-of-Our-Projects
git switch -c import/chatgpt-library-2026-12-31
\`\`\`

## 3. تنظيم الملفات

### الخيار أ: استخدام ZIP الكامل

\`\`\`powershell
python .\tools\organize_chatgpt_export.py --archive "$HOME\Downloads\ChatGPT_Library_Export_2026-12-31.zip" --repo .
\`\`\`

### الخيار ب: استخدام الأجزاء السبعة

نزّل الأجزاء السبعة وضعها في مجلد التنزيلات نفسه، ثم نفّذ هذا الأمر في PowerShell (سطر واحد):

\`\`\`powershell
python .\tools\organize_chatgpt_export.py --archive "$HOME\Downloads\ChatGPT_Library_Export_2026-12-31_part01-of-07.zip" "$HOME\Downloads\ChatGPT_Library_Export_2026-12-31_part02-of-07.zip" "$HOME\Downloads\ChatGPT_Library_Export_2026-12-31_part03-of-07.zip" "$HOME\Downloads\ChatGPT_Library_Export_2026-12-31_part04-of-07.zip" "$HOME\Downloads\ChatGPT_Library_Export_2026-12-31_part05-of-07.zip" "$HOME\Downloads\ChatGPT_Library_Export_2026-12-31_part06-of-07.zip" "$HOME\Downloads\ChatGPT_Library_Export_2026-12-31_part07-of-07.zip" --repo .
\`\`\`

الأجزاء ملفات ZIP مستقلة، وليست أجزاءً ثنائية يجب دمجها يدوياً. مرّرها كلها إلى السكربت في عملية واحدة كي يُنشئ فهرساً وبصمات مجمّعة لجميع الملفات.

## 4. مراجعة ما تم قبل الرفع

\`\`\`powershell
git status --short
\`\`\`

راجع خصوصاً:

- \`90-Needs-Classification/\`: الملفات التي لا يكفي اسمها لتحديد المشروع بثقة.
- \`00-Metadata/FILE_CATALOG.csv\`: مسار كل ملف في ZIP ومكانه المقترح داخل المستودع.
- \`00-Metadata/MANIFEST_SHA256.txt\`: بصمات SHA-256 للملفات المستوردة.
- \`00-Metadata/ARCHIVE_IMPORT_REPORT.json\`: عدد الملفات والحجم ونتيجة الاستيراد.

لا تحذف ملفات النسخ القديمة ولا تدمجها لمجرد تشابه الأسماء.

## 5. إنشاء commit ورفع فرع الاستيراد

\`\`\`bash
git add 00-Metadata 01-Corp_Engine 02-miniaudio 03-Carnivores 04-Other-Projects 90-Needs-Classification
git commit -m "archive: import organized project library"
git push -u origin import/chatgpt-library-2026-12-31
\`\`\`

بعد نجاح الرفع، افتح Pull Request من فرع \`import/chatgpt-library-2026-12-31\` إلى \`main\`، وراجع الفهرس وقائمة التصنيف قبل الدمج.

## ملاحظات مهمة

- السكربت يقرأ كل ZIP حتى نهاية كل ملف، وبالتالي يتحقق من CRC أثناء الاستيراد.
- يحافظ على بيانات الملفات ويحسب SHA-256 جديداً لكل ملف في مساره النهائي.
- لا يستبدل ملفاً موجوداً؛ إذا وجد تعارض اسم يضيف لاحقة \`__duplicate_N\`.
- لا ترفع ملف ZIP الخارجي إلى Git؛ ارفع محتوياته المنظمة فقط.
- لا تنفذ \`git push --force\`.
