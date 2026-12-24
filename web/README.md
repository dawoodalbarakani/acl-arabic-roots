# ACL Roots Web App

واجهة عربية RTL لاستكشاف قاعدة الجذور `database/acl_roots.sqlite3`. التطبيق **للقراءة فقط**: لا ينشئ جذوراً ولا يعدل الحالات أو الإحالات.

## التشغيل

```bash
python3 web/server.py --host 127.0.0.1 --port 8787
```

ثم افتح `http://127.0.0.1:8787`. يمكن تحديد ملف قاعدة آخر عبر `ACL_ROOTS_DB=/path/to/acl_roots.sqlite3`.

## API
- `GET /api/stats`
- `GET /api/roots?q=&letter=&status=&type=&source=&limit=30&offset=0`
- `GET /api/roots/{id}`
- `GET /api/sources`
- `GET /api/health`

يستخدم الخادم SQLite بوضع `mode=ro` و`query_only`، والاستعلامات ذات معاملات مربوطة. لا توجد واجهة اعتماد/تحرير في هذه النسخة؛ قرارات التوثيق تبقى ضمن سير العمل التحريري المعتمد.

## الاختبارات

```bash
python3 -m unittest discover -s web/tests -v
node --check web/static/app.js
python3 -m py_compile web/server.py
```
