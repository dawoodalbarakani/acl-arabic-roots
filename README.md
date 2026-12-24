# معجم الجذور الصرفية العربية — ACL Arabic Roots

قاعدة بيانات مفتوحة ومُوثّقة للجذور الصرفية العربية، بوصفها مكوّناً من مشروع **معجم البركاني (Arabic Comprehensive Lexicon)**.

> **حالة البيانات:** تضم قاعدة SQLite عدد 7,051 مرشحاً ثلاثياً مستخرجاً من مصادر معجمية. جميع السجلات `candidate` وغير متحققة (`verified=0`)؛ هذه فهرسة عناوين مواد وليست حصراً نهائياً أو اعتماداً صرفياً شاملاً.

## Monorepo

هذا المستودع يستخدم pnpm workspaces للواجهة الأمامية والحزم المشتركة، مع خدمة Python مستقلة لواجهة API.

```text
apps/
  web/                 Next.js App Router + Tailwind CSS + shadcn-style UI
  api/                 FastAPI + SQLAlchemy 2 + Alembic
packages/
  config/              Shared workspace configuration (reserved)
database/              SQLite database, schema and ingestion/audit tools
docs/                  Data model and source documentation
web/                   Legacy static read-only explorer (kept for compatibility)
pnpm-workspace.yaml
```

## المتطلبات
- Node.js 20.9 أو أحدث وpnpm 10/12.
- Python 3.11 أو أحدث.

## التشغيل المحلي

```bash
pnpm install
cd apps/api
python -m venv .venv && . .venv/bin/activate
pip install -e '.[dev]'
uvicorn app.main:app --reload --port 8017
```

في نافذة طرفية أخرى من جذر المستودع:

```bash
pnpm dev:web
```

افتح `http://localhost:3000`. يمرّر Next.js طلبات `/api/*` إلى FastAPI على المنفذ 8000. يمكن تغيير الوجهة عبر `apps/web/.env.local` باستخدام `ACL_API_INTERNAL_URL`.

## الأوامر
- `pnpm build` — بناء واجهة Next.js.
- `pnpm lint` — فحص ESLint.
- `pnpm typecheck` — فحص TypeScript.
- `pnpm test:api` — اختبارات FastAPI (بعد تثبيت تبعيات Python).

## API
- `GET /api/health`
- `GET /api/stats`
- `GET /api/roots?q=&letter=&status=&type=&source=&limit=25&offset=0`
- `GET /api/roots/{id}`
- `GET /api/sources`

## سلامة البيانات
- واجهة API للقراءة فقط؛ اتصال SQLite يستخدم `mode=ro` و`PRAGMA query_only=ON`.
- لا ترفع أي سجل إلى `attested` دون إحالة موضعية متحققة وقرار تحريري.
- لا تدّعي البيانات حصر جميع جذور العربية.
- البيانات المعجمية تخضع لتراخيص مصادرها؛ ترخيص الكود لا يغيّر تراخيص البيانات.

## قاعدة البيانات
قاعدة SQLite الحالية في `database/acl_roots.sqlite3`، ومخططها في `database/schema.sql`. يدعم API SQLite افتراضياً ويمكن توجيهه إلى PostgreSQL عبر `DATABASE_URL`. Alembic يبدأ من baseline للمخطط الموجود؛ راجع أي ترحيل مستقبلي قبل تطبيقه.

## المساهمة
يرجى فتح Issue قبل إدخال دفعات كبيرة من البيانات، مع اسم المصدر والطبعة والموضع الدقيق والترخيص والتحليل المقترح.

## الترخيص
الكود والمخططات: MIT ما لم يذكر خلاف ذلك. البيانات المعجمية والمقتطفات المصدرية تخضع لتراخيص مصادرها ولا يشملها ترخيص الكود تلقائياً.
